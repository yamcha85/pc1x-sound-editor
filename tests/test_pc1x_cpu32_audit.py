import unittest

from tools.pc1x_discovery import cpu32_memory as memory
from tools.pc1x_discovery import cpu32_objects as objects
from tools.pc1x_discovery import cpu32_parameter_audit as audit
from tools.pc1x_discovery import cpu32_trace as cpu

BASE = 0x10000


def fixture(parts, excluded=(), base=BASE):
    data = bytearray(b"\x4a\xfc" * 100)
    for offset, contents in parts.items():
        raw = bytes.fromhex(contents) if isinstance(contents, str) else contents
        data[offset:offset + len(raw)] = raw
    return cpu.Image(bytes(data), base, tuple((base + lo, base + hi) for lo, hi in excluded))


class Cpu32AuditTests(unittest.TestCase):
    def test_mapping_uses_reachable_absolute_transfer_and_balanced_prologues(self):
        parts = {
            0: "4e56 0000 4eb9 00010040 4e5e 4e75",
            0x40: "48e7 8000 7001 4cdf 0001 4e75",
            0x60: "4e56 0000 4e5e 4e75",
        }
        image = fixture(parts, ((0x60, 0x68),))
        frames = cpu.framed_entries(image)
        routines, starts = cpu.recover(image, frames)
        checked = cpu.map_checks(image, starts, frames, (0, 2, 0x100))
        self.assertEqual(set(frames), {BASE, BASE + 0x40})
        self.assertEqual(checked["rooted_absolute_sites"], 1)
        self.assertEqual([r["rooted_absolute_sites_at_framed_entries"] for r in checked["tested_maps"]], [1, 0, 0])
        self.assertEqual(routines[BASE].transfers, {BASE + 4: BASE + 0x40})
        self.assertIsNone(image.decode(BASE + 0x60))

        rebased = fixture(parts, ((0x60, 0x68),), base=BASE + 0x100)
        frames = cpu.framed_entries(rebased)
        _, starts = cpu.recover(rebased, frames)
        wrong = cpu.map_checks(rebased, starts, frames, (0, 0x100))
        self.assertEqual([r["rooted_absolute_sites_at_code"] for r in wrong["tested_maps"]], [0, 1])

    def test_data_boundary_rejects_partly_overlapping_instructions(self):
        image = fixture({0: "4e56 0000 4e5e 4e75"}, ((2, 4),))
        self.assertIsNone(image.decode(BASE))
        self.assertIsNone(image.decode(BASE + 1))
        self.assertFalse(cpu.framed_entries(image))

    def test_bounded_pc_indexed_switch_expands_paths(self):
        # Compare d0.w with one, branch to default, load a signed word
        # displacement from the synthetic table, then jump from its base.
        raw = "0c40 0001 6214 303b 0206 4efb 0002 0004 0008 7001 4e75 7002 4e75 7000 4e75"
        image = fixture({0: raw})
        routine = cpu.walk(image, BASE)
        self.assertEqual(routine.unresolved, {BASE + 10})
        switches = cpu.bounded_switches(image, routine.nodes)
        self.assertEqual(switches[BASE + 10].targets, (BASE + 18, BASE + 22))
        audited = cpu.walk(image, BASE, switches)
        self.assertEqual(audited.returns, {BASE + 20, BASE + 24, BASE + 28})
        self.assertFalse(audited.unresolved)
        self.assertNotIn(BASE + 14, audited.nodes)

    def test_missing_bound_or_odd_switch_target_fails_closed(self):
        parts = {
            0: "0c40 0001 6214 303b 0206 4efb 0002 0004 0008 7001 4e75 7002 4e75 7000 4e75",
        }
        for offset, corrupt in ((4, "6e14"), (14, "0005"), (14, "0000"), (8, "0006")):
            with self.subTest(offset=offset, corrupt=corrupt):
                image = fixture(dict(parts) | {offset: corrupt})
                routine = cpu.walk(image, BASE)
                self.assertFalse(cpu.bounded_switches(image, routine.nodes))
                self.assertIn(BASE + 10, routine.unresolved)
        image = fixture(dict(parts) | {0x30: "60d8"})
        bypass = cpu.walk(image, BASE + 0x30)
        routine = cpu.walk(image, BASE)
        self.assertFalse(cpu.bounded_switches(image, routine.nodes | bypass.nodes))

    def test_indirect_jumps_require_pointer_provenance(self):
        image = fixture({0: "41f9 00010040 4ed0", 0x40: "7001 4e75", 0x50: "4ed1"})
        routines = {addr: cpu.walk(image, addr) for addr in (BASE, BASE + 0x40, BASE + 0x50)}
        report = memory.inspect_provenance(image, routines, (BASE + 0x70, BASE + 0x80), {}, set())
        self.assertEqual(report["indirect"], {BASE + 6: {BASE + 0x40}, BASE + 0x50: {None}})
        self.assertEqual(routines[BASE].unresolved, {BASE + 6})
        self.assertEqual(audit.call_edges(routines, {BASE + 6: BASE + 0x40})[BASE],
                         {BASE + 0x40: BASE + 6})

    def test_foreign_slot_keeps_unknown_target_and_records_initializer_evidence(self):
        image = fixture({
            0: "2079 00040000 4ed0",
            0x20: "23fc 00010040 00040000 4e75",
            0x40: "7001 4e75",
        })
        routines = {addr: cpu.walk(image, addr) for addr in (BASE, BASE + 0x20, BASE + 0x40)}
        report = memory.inspect_provenance(image, routines, (BASE + 0x70, BASE + 0x80), {}, set())
        self.assertEqual(report["indirect"][BASE + 6], {None})
        self.assertEqual(report["slots"][BASE + 6], {0x40000})
        self.assertEqual(report["slot_stores"][0x40000], {BASE + 0x40})

    def test_copy_backedge_and_primary_byte_are_traced_to_distinct_sources(self):
        image = fixture({
            0: "41f9 00010060 1028 0002 4880 4e75",
            0x20: "41f9 00010060 43f9 00040000 12d8 51c9 fffc 4e75",
            0x60: "5050 807f",
        }, ((0x60, 0x70),))
        routines = {addr: cpu.walk(image, addr) for addr in (BASE, BASE + 0x20)}
        field = "filter_coarse_candidate_unverified"
        report = memory.inspect_provenance(image, routines, (BASE + 0x60, BASE + 0x70),
                                           {(BASE + 0x62, 1): {field}}, {(1, 2)})
        self.assertEqual(report["field_reads"][field], {(BASE + 6, BASE + 0x62)})
        self.assertEqual(report["displacement_candidates"][(1, 2)], {BASE + 6})
        self.assertEqual(report["copies"][BASE + 0x2c], {(BASE + 0x2e, BASE + 0x60, 0x40000)})

    def test_ambiguous_join_keeps_descriptor_provenance_unresolved(self):
        image = fixture({0: "6708 41f9 00010060 6006 41f9 00010070 1028 0002 4e75"})
        routine = cpu.walk(image, BASE)
        field = "filter_coarse_candidate_unverified"
        report = memory.inspect_provenance(image, {BASE: routine}, (BASE + 0x60, BASE + 0x80),
                                           {(BASE + 0x62, 1): {field}}, {(1, 2)})
        self.assertFalse(report["field_reads"])
        self.assertEqual(report["displacement_candidates"][(1, 2)], {BASE + 16})

    def test_claims_separate_wrong_version_conflicting_and_unresolved_flow(self):
        image = fixture({0: "41f9 00010060 1028 0002 4880 4ed1"})
        routine = cpu.walk(image, BASE)
        field = "filter_coarse_candidate_unverified"
        identity = ("2.02", "f" * 64)
        claim = dict(os_version=identity[0], image_sha256=identity[1], field=field,
                     scope=dict(bank="Primary", program_number=1, layer_index=0),
                     load=[BASE + 6, BASE + 0x62], flow=[BASE + 6, BASE + 10],
                     interpretation="signed byte hypothesis")
        claims = [claim, dict(claim, interpretation="lookup hypothesis"), dict(claim, os_version="1.01"),
                  dict(claim, image_sha256="0" * 64), dict(claim, load=[BASE + 6, BASE + 0x63]),
                  dict(claim, flow=[BASE + 6, BASE + 10, BASE + 12, BASE + 0x70]),
                  dict(claim, scope=dict(bank="Primary", program_number=1, layer_index=1))]
        field_reads = {field: {(BASE + 6, BASE + 0x62)}}
        contexts = {(field, BASE + 0x62): {(1, 0)}}
        result = audit.classify_claims(claims, identity, field_reads, {BASE: routine}, contexts)
        self.assertEqual([row["state"] for row in result], [
            "conflicting_interpretations", "conflicting_interpretations", "incompatible_image",
            "incompatible_image", "unanchored_load", "unresolved_flow", "incompatible_scope",
        ])
        self.assertEqual(audit.classify_claims([claim], identity, field_reads, {BASE: routine}, contexts)[0]["state"],
                         "static_route_only")
        with self.assertRaisesRegex(ValueError, "Primary Program"):
            audit.classify_claims([dict(claim, scope=dict(claim["scope"], arbitrary=True))], identity,
                                  field_reads, {BASE: routine}, contexts)
        with self.assertRaisesRegex(ValueError, "audited catalog"):
            audit.classify_claims([dict(claim, field="made_up")], identity, field_reads, {BASE: routine}, contexts)

    def test_register_overwrite_and_different_load_sites_never_prove_interpretation(self):
        image = fixture({0: "41f9 00010060 1028 0002 7000 1028 0002 4880 4ed1"})
        routine = cpu.walk(image, BASE)
        field = "filter_coarse_candidate_unverified"
        identity = ("2.02", "f" * 64)
        address = BASE + 0x62
        claim = dict(os_version=identity[0], image_sha256=identity[1], field=field,
                     scope=dict(bank="Primary", program_number=1, layer_index=0),
                     load=[BASE + 6, address], flow=[BASE + 6, BASE + 10, BASE + 12, BASE + 16],
                     interpretation="first load is signed")
        other = dict(claim, load=[BASE + 12, address], flow=[BASE + 12, BASE + 16],
                     interpretation="second load is a selector")
        arguments = (identity, {field: {(BASE + 6, address), (BASE + 12, address)}},
                     {BASE: routine}, {(field, address): {(1, 0)}})
        result = audit.classify_claims([claim], *arguments)
        self.assertEqual(result[0]["state"], "static_route_only")
        self.assertFalse(result[0]["value_flow_verified"])
        self.assertFalse(result[0]["interpretation_verified"])
        result = audit.classify_claims([claim, other], *arguments)
        self.assertEqual([row["state"] for row in result], ["conflicting_interpretations"] * 2)

    def test_numeric_pointer_runs_are_detected_without_labelling_access(self):
        records = [BASE + i for i in (0x20, 0x24, 0x28, 0x2c)]
        raw = b"".join(n.to_bytes(4, "big") for n in records)
        image = fixture({0x40: raw})
        self.assertEqual(memory.ordered_record_tables(image, records)["absolute32"],
                         [(BASE + 0x40, 4), (BASE + 0x44, 4)])
        runs = memory.pointer_runs(image, records)
        self.assertEqual(runs, [tuple((BASE + 0x40 + 4 * i, address) for i, address in enumerate(records))])

    def test_diagnostic_anchor_paths_use_instruction_operands_and_calls(self):
        image = fixture({
            0: "41f9 00010060 6100 0018 4e75",
            0x20: "41f9 00010080 4e75",
            0x60: b"toy program status\0",
            0x80: b"toy algorithm error\0",
        })
        r, starts = cpu.recover(image, {BASE})
        roles, refs = audit.diagnostic_strings(image, starts, r)
        self.assertEqual(len(refs["algorithm_diagnostic"]), 1)
        self.assertEqual(audit.rooted_paths(roles, audit.call_edges(r, {}))["program_to_algorithm_diagnostic"],
                         [[dict(caller=BASE, site=BASE + 6, callee=BASE + 0x20)]])

    def test_stack_registration_and_conditional_method_dispatch_are_proven_separately(self):
        header = BASE + 0x70
        methods = [BASE + offset for offset in (0xa0, 0xa4, 0xa8, 0xac, 0xb0)]
        table = b"\0" * 12 + b"".join(n.to_bytes(4, "big") for n in methods) + b"\0" * 8
        image = fixture({
            0: "4879 00010070 6100 0018 4e75",
            0x20: "226f 0004 2b49 0008 4e75",
            0x40: "41ed 0008 2250 2269 000c 4e91 4e75",
            0x70: table,
        }, ((0x70, 0x98),))
        routines = {addr: cpu.walk(image, addr) for addr in (BASE, BASE + 0x20, BASE + 0x40)}
        headers = objects.record_headers(memory.pointer_runs(image, methods))
        self.assertEqual(list(headers), [header])
        registrations = objects.registrations(routines, headers)
        self.assertEqual(registrations, [objects.Registration(header, BASE, BASE + 6, BASE + 0x20, BASE + 0x24, 8)])
        calls = objects.conditional_calls(image, routines, headers, registrations)
        self.assertEqual(calls, [objects.ConditionalCall(header, BASE + 0x4a, 0, header + 12, methods[0])])
        self.assertFalse(objects.conditional_calls(image, routines, headers, []))
        self.assertIn(BASE + 0x4a, routines[BASE + 0x40].unresolved)


if __name__ == "__main__":
    unittest.main()
