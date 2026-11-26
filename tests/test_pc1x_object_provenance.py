import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_provenance as p
from tools.pc1x_discovery import cpu32_trace as cpu
from tools.pc1x_discovery import pc1x_object_provenance as audit
from tools.pc1x_discovery import pc1x_provenance_paths as paths
from tools.pc1x_discovery import pc1x_rom_loader as rom


def ins(kind, *arguments):
    return p.Instruction(kind, arguments)


def ordinary(instructions, result=None, arguments=()):
    return p.Routine(arguments, {"entry": p.Block(tuple(instructions), result=result)})


def state():
    return p.State({"factory-a": p.Region(0, 120, True), "factory-b": p.Region(0, 144, True),
                    "scratch": p.Region(0, 32), "a5": p.Region(-1024, 1024)})


class ObjectProvenanceTests(unittest.TestCase):
    def test_interprocedural_stack_argument_copy_and_field_offset(self):
        stack = p.Var("sp")
        memory = p.Pointer("scratch")
        leaf = ordinary((
            ins("load", "src", p.Advance(stack, 4), 4),
            ins("copy", p.Var("src"), memory, 16),
            ins("load", "field", p.Advance(memory, 2), 1),
        ), p.Var("field"), ((4, 4),))
        caller = ordinary((ins("call", "value", "leaf", (p.Pointer("factory-a", 48),)),), p.Var("value"))
        rows = p.Engine({"caller": caller, "leaf": leaf}).run("caller", state())
        self.assertEqual(p.consensus(rows), p.Span(p.Pointer("factory-a", 50), 1))
        self.assertEqual([step.kind for step in rows[0].state.evidence], ["call", "load", "copy", "load"])

    def test_conflicting_copy_paths_survive_without_invented_consensus(self):
        out = p.Pointer("scratch")
        routine = p.Routine((), {
            "entry": p.Block((), ("one", "two")),
            "one": p.Block((ins("copy", p.Pointer("factory-a", 16), out, 6),), ("join",)),
            "two": p.Block((ins("copy", p.Pointer("factory-b", 16), out, 6),), ("join",)),
            "join": p.Block((ins("load", "value", out, 2),), result=p.Var("value")),
        })
        rows = p.Engine({"branch": routine}).run("branch", state())
        self.assertEqual({row.value for row in rows}, {p.Span(p.Pointer("factory-a", 16), 2),
                                                     p.Span(p.Pointer("factory-b", 16), 2)})
        self.assertIsNone(p.consensus(rows))

    def test_unknown_alias_invalidates_prior_writable_origin_only(self):
        memory = p.Pointer("scratch")
        body = ordinary((
            ins("copy", p.Pointer("factory-a", 0), memory, 8),
            ins("store", None, 1, 77),
            ins("load", "value", memory, 2),
            ins("load", "constant", p.Pointer("factory-a", 0), 2),
        ), p.Var("value"))
        row, = p.Engine({"caller": body}).run("caller", state())
        self.assertIsNone(row.value)
        self.assertIn("unknown_alias", row.state.issues)
        self.assertEqual(row.state.evidence[-1].value, p.Span(p.Pointer("factory-a"), 2))

    def test_out_of_bounds_copy_does_not_partially_validate_destination(self):
        out = p.Pointer("scratch")
        routine = ordinary((
            ins("copy", p.Pointer("factory-a", 16), out, 16),
            ins("copy", p.Pointer("factory-a", 117), out, 16),
            ins("load", "field", out, 1),
        ), p.Var("field"))
        row, = p.Engine({"copy": routine}).run("copy", state())
        self.assertIsNone(row.value)
        self.assertIn("copy_bounds", row.state.issues)

    def test_opaque_nested_call_clobbers_values_and_slots(self):
        child = ordinary((ins("indirect"),))
        parent = ordinary((
            ins("load", "field", p.Pointer("factory-a", 3), 1),
            ins("copy", p.Pointer("factory-a", 18), p.Pointer("scratch"), 4),
            ins("call", "unused", "opaque", ()),
        ), p.Var("field"))
        row, = p.Engine({"caller": parent, "opaque": child}).run("caller", state())
        self.assertIsNone(row.value)
        self.assertIn("indirect_call", row.state.issues)
        self.assertIsNone(row.state.load(p.Pointer("scratch"), 1))

    def test_unsupported_instruction_and_unresolved_direct_call_fail_closed(self):
        programs = {
            "unsupported": ordinary((ins("set", "known", 33), ins("opaque_opcode")), p.Var("known")),
            "unresolved": ordinary((ins("call", "result", "missing", ()),), p.Var("result")),
        }
        for routine, issue in (("unsupported", "unsupported_instruction"), ("unresolved", "call_unresolved")):
            row, = p.Engine(programs).run(routine, state())
            self.assertIsNone(row.value)
            self.assertIn(issue, row.state.issues)

    def test_callee_stack_pointer_ends_at_frame_return(self):
        child = ordinary((), p.Var("sp"))
        parent = ordinary((ins("call", "reference", "child", ()),), p.Var("reference"))
        row, = p.Engine({"parent": parent, "child": child}).run("parent", state())
        self.assertIsNone(row.value)
        self.assertIn("stack_escape", row.state.issues)

    def test_non_dsp_prefix_predicts_positions_without_reading_descriptor_bytes(self):
        record = bytearray(164)
        record[16:18] = b"@c"
        record[88:90] = b"@c"
        record[48:51] = b"xxx"
        record[120:123] = b"yyy"
        params = (b"@c", 32, 24, "2.02")
        self.assertEqual(audit.predict_descriptors(record, 8, *params), [48, 120])
        self.assertEqual(audit.predict_descriptors(record, 10, *params), [])
        expected = dict(version="2.02", record_number=3, positions=[48, 120])
        self.assertFalse(audit.layout_match(expected, dict(expected, record_number=4)))
        self.assertFalse(audit.layout_match(expected, dict(expected, positions=[120, 48])))
        self.assertFalse(audit.layout_match(expected, dict(expected, version="1.01")))
        with self.assertRaises(ValueError):
            audit.predict_descriptors(record, 8, *params[:-1], "1.01")

    def test_grouped_boot_installation_bounds_and_counter(self):
        image = fixture({0: "41f900010040 43edfff0 303c0001 22c8 51c8fffc 4e75", 0x40: "4e75"})
        routine = cpu.walk(image, BASE)
        rule = dict(first_slot=-16, stride=4, slots=2)
        installed, loops = paths.install_blocks(image, {BASE: routine}, rule)
        self.assertEqual(installed, {0: BASE + 0x40, 1: BASE + 0x40})
        self.assertEqual(len(loops), 1)
        with self.assertRaisesRegex(ValueError, "unbounded"):
            paths.install_blocks(image, {BASE: routine}, dict(rule, slots=1))

    def test_signed_chunk_walk_validates_registered_objects_and_bounds(self):
        one = b"\xb0\x07\x00\x0c" + bytes(8)
        two = b"\xb1\x09\x00\x0e" + bytes(10)
        chunk = (-(4 + len(one) + len(two))).to_bytes(4, "big", signed=True) + one + two
        positive = b"\x00\x00\x00\x06xx"
        raw = bytes(32) + positive + chunk + bytes(4)
        base = BASE + 0x40
        image = fixture({0x40: raw})
        blocks, records = rom.scan_region(image, base, len(raw))
        self.assertEqual([result["object_count"] for result in blocks], [0, 2])
        self.assertEqual([(row.family, row.ident, row.size) for row in records], [(140, 7, 12), (140, 265, 14)])
        with self.assertRaisesRegex(ValueError, "exceeds"):
            rom.scan_region(image, base, 48)
        broken = raw.replace(b"\xb1\x09\x00\x0e", b"\xb1\x09\x00\x0f")
        with self.assertRaisesRegex(ValueError, "does not fit"):
            rom.scan_region(fixture({0x40: broken}), base, len(raw))

    def test_real_pointer_roundtrip_does_not_construct_a_runtime_address(self):
        image = fixture({})
        record = rom.Record(BASE + 16, 24, 138, 7)
        details = rom.registry_roundtrip(record, 1, 15, image, 8)
        self.assertEqual(details[-1]["value"], dict(origin=dict(base="rom", offset=24), width=1))
        with self.assertRaisesRegex(ValueError, "outside"):
            rom.registry_roundtrip(record, 8, 15, image, 8)
        with self.assertRaisesRegex(ValueError, "outside bounded ROM object"):
            rom.registry_roundtrip(record, 1, 15, image, 24)

    def test_native_object_trampoline_can_bind_a_tag_without_running_hardware(self):
        module = bytes.fromhex("6201 0012 0002 41f900010070 2b48fff0 4e75")
        image = fixture({0: "6100000e 4e75", 0x10: "206f0004 5888 d0d0 4ed0", 0x30: module, 0x70: "4e75"})
        routines = {addr: cpu.walk(image, addr) for addr in (BASE, BASE + 0x10)}
        region = {"records": [rom.Record(BASE + 0x30, len(module), 98, 1)]}
        dispatch = dict(first_slot=-16, slots=2)
        modules, binding = rom.native_registrations(image, routines, BASE, [region], dispatch)
        self.assertEqual(binding, {0: BASE + 0x70})
        self.assertEqual(modules[0]["entry"], BASE + 0x36)
        with self.assertRaisesRegex(ValueError, "competing"):
            rom.native_registrations(image, routines, BASE, [region, region], dispatch)

    def test_program_scanner_requires_initialized_lengths_and_safe_terminator(self):
        raw = bytes((8, 2, 99, 88, 80)) + bytes(7) + bytes(2)
        self.assertEqual(rom.walk_program_tags(raw, 0, {8: 4, 80: 8}), ([(0, 8), (4, 80)], 12))
        self.assertEqual(rom.walk_program_tags(raw, 0, {8: 0, 80: 8}), ([], None))
        self.assertEqual(rom.walk_program_tags(raw, 0, {8: 4, 80: 18}), ([(0, 8)], None))
        with self.assertRaisesRegex(ValueError, "outside Program record"):
            rom.walk_program_tags(raw, -1, {8: 4, 80: 8})

    def test_native_header_guard_uses_the_first_consumed_byte(self):
        image = fixture({0: "101b 0c000002 6d06 0c000009 6e02 4e75 4e75"})
        self.assertEqual(rom.initial_header_guard(cpu.walk(image, BASE)), (BASE, (2, 9)))
        trace = {"slot": -16, "tag_advances_cursor": True}
        result, _, issues = paths.replay_program_tag_consumption(16, 10, trace, initialized=True)
        self.assertEqual(result, p.Span(p.Pointer("factory", 11), 1))
        self.assertEqual(issues, [])
        result, _, issues = paths.replay_program_tag_consumption(11, 10, trace, initialized=True)
        self.assertIsNone(result)
        self.assertTrue(issues)
        with self.assertRaisesRegex(ValueError, "does not advance"):
            paths.replay_program_tag_consumption(16, 10, dict(trace, tag_advances_cursor=False), initialized=True)

    def test_public_schema_rejects_raw_attachment_and_writes(self):
        schema = json.loads((Path(__file__).resolve().parents[1] / "schemas/pc1x-object-provenance.schema.json").read_bytes())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        summary = dict(
            schema_version=audit.VERSION, visibility="aggregate", os_version="2.02",
            source_sha256={name: "a" * 64 for name in ("archive", "solar", "piano", "atlas", "decoded_image")},
            input_coverage={}, runtime_context={}, method_ownership={"definition_frontiers": {}},
            factory_provenance={"layout": dict(
                by_partition=dict(anchor={}, discovery={}, holdout={}), controls={},
                non_dsp_prefix_bytes=32, descriptor_group_bytes=48, independent_reference_records=2,
            )}, copying={"bounded_widths": []}, alternative_object_lookup={},
            native_loader={"traversal": {"anchor": {}, "discovery": {}, "holdout": {}}},
            evidence=dict(verified_filter_coarse_reads=0, verified_filter_coarse_conversions=0,
                          independent_same_os_semantic_observations=0, writable_fields=0),
        )
        self.assertTrue(validator.is_valid(summary))
        self.assertFalse(validator.is_valid(dict(summary, raw_bytes="bad")))
        self.assertFalse(validator.is_valid(dict(summary, evidence=dict(summary["evidence"], writable_fields=1))))


if __name__ == "__main__":
    unittest.main()
