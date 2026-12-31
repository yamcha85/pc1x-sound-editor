"""Inspect a PC1X OS 1.01 factory layer without writing or sending a Program.

Example: python -m tools.decode_pc1x_layer_firmware 81 1
"""
import argparse
import json
from pathlib import Path

from tools.decode_pc1x_lfo_firmware import LfoDecoder, add_layout_options
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
from tools.verify_program_identity import verified_program


def _ranges(header):
    # C-PC1X-132. The second range is the internal velocity class.
    low, high, packed = header[4:7]
    first, last = (packed >> 3) & 7, (~packed) & 7
    if low > high or first > last:
        raise ValueError("Inverted layer limits")
    # C-PC1X-153: this interval is after an unknown input transformation.
    # Zero takes a different branch in the traced note-on path.
    return {
        "note": [low, high],
        "velocity_class": [first, last],
        "velocity_after_mapping_7bit": {
            "class_interval": [first * 16, last * 16 + 15],
            "traced_note_on_interval": [max(1, first * 16), last * 16 + 15],
            "input_mapping": "unknown",
        },
    }


def _velocity_curve(points):
    # C-PC1X-154: bounded interpolation for the verified factory objects.
    if len(points) != 8 or sorted(set(points)) != list(points) or not all(0 < x < 128 for x in points):
        raise ValueError("Unsupported velocity curve points")
    knots = [(0, 0)] + [(x, 4095 + 4096 * i) for i, x in enumerate(points)] + [(128, 32767)]
    values = [None] * 128
    index = accumulator = 0
    for end, ordinate in knots[1:]:
        delta = (ordinate << 16) - accumulator
        step = delta // (end - index) if delta >= 0 else -((-delta) // (end - index))
        while index < end:
            value = accumulator >> 24
            values[index] = max(1, value) if index else value
            index += 1
            accumulator += step
    return values


def _factory_velocity_selector(data, records, curve_ids):
    # C-PC1X-157: factory object 100/16 supplies this configuration word.
    matches = [r for r in records if r.family == 100 and r.ident == 16]
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous factory velocity configuration")
    record = matches[0]
    start, end = record.address, record.address + record.size
    if start < 0 or end > len(data) or start + 6 > end:
        raise ValueError("Invalid factory velocity configuration")
    body = start + 4 + int.from_bytes(data[start+4:start+6], "big")
    if body < start + 6 or body + 6 > end:
        raise ValueError("Invalid factory velocity configuration body")
    curve_id = int.from_bytes(data[body+4:body+6], "big")
    if curve_id not in curve_ids:
        raise ValueError("Unsupported factory velocity curve")
    return curve_id


def _signed(block, pos):
    return int.from_bytes(block[pos:pos+1], "big", signed=True)


def _constant_sources(data):
    # C-PC1X-144. Both paths must point to the same literal in their own slot.
    values = {}
    for code in range(256):
        pos = 173254 + 8 * code
        slot = data[pos:pos+8]
        if slot[:6] == bytes.fromhex("41fa00044e75") and slot == data[pos+2048:pos+2056]:
            values[code] = int.from_bytes(slot[6:], "big", signed=True)
    return values


def _update_only_constants(data):
    # C-PC1X-164. The Note On entry is not recognized as a literal.
    values = {}
    for code in range(256):
        pos = 173254 + 8 * code
        update, note_on = data[pos:pos+8], data[pos+2048:pos+2056]
        if update[:6] == bytes.fromhex("41fa00044e75") and note_on[:6] != bytes.fromhex("41fa00044e75"):
            values[code] = int.from_bytes(update[6:], "big", signed=True)
    return values


def _note_on_cell_offsets(data, codes):
    # C-PC1X-166. Accept only LEA displacement(A4), RTS, NOP slots.
    offsets = {}
    for code in codes:
        pos = 175302 + 8 * code
        slot = data[pos:pos+8]
        if slot[:2] == bytes.fromhex("41ec") and slot[4:] == bytes.fromhex("4e754e71"):
            offsets[code] = int.from_bytes(slot[2:4], "big", signed=True)
    return offsets


def _attach_phase_constant(source, values, note_on_offsets=None):
    code = source["code"]
    if code in values:
        source["phase_constant"] = {
            "update_word": values[code],
            "note_on_word": None,
            "note_on_status": "not_resolved_by_literal_check",
        }
        if note_on_offsets is not None and code in note_on_offsets:
            source["phase_constant"]["note_on_cell"] = {
                "base": "a4_at_source_call", "offset": note_on_offsets[code],
                "object_identity": "unknown", "writer": "unknown",
            }


def _source(code):
    result = {
        "code": code, "compiled_selector": 8 * code,
        "meaning": "constant_zero" if code == 0 else "unknown",
    }
    # C-PC1X-152. The dispatcher can write the same controller cell.
    if code in (1, 2, 3, 4, 9) or 12 <= code <= 31:
        result["controller_cell"] = code
    # C-PC1X-159. The direct write has additional state-dependent branches.
    if code == 6:
        result["conditional_controller_update"] = {
            "scope": "direct_branch_only",
            "source_cell_offset": 0x6e,
            "controller_codes": [6, 38],
            "state_byte_a4_0x30_excluded": [3, 12],
            "controller_38_uses_previous_cell": True,
            "other_paths": "unresolved",
            "runtime_value": "unknown",
        }
    # C-PC1X-174/190. Cross-event identity and retention were assumed in the replay.
    if code in (66, 67):
        result["controller_note_on_path"] = {
            "dispatcher_controller": code, "cell_offset": 0xa6 if code == 66 else 0xa8,
            "same_channel": "required_not_verified",
            "retention_between_events": "unverified",
            "physical_origin": "unknown", "runtime_value": "unknown",
        }
    return result


def _modulation_source(code, constants):
    source = _source(code)
    if code in constants:
        source["constant_word"] = constants[code]
        source["meaning"] = "constant" if constants[code] else "constant_zero"
    return source


def _attach_program_initial(source, words):
    code = str(source["code"])
    if code in words:
        source["program_initial"] = {
            "word": words[code],
            "condition": "without_external_override",
            "runtime_value": "unknown",
        }


def _attach_fun_update(item):
    # C-PC1X-203: this describes the callback only if it is actually called.
    if item.get("function_code") == 70:
        item["update_if_called"] = {
            "result_longword": 0,
            "source_values_read": False,
            "activation": "unknown",
            "routing": "unknown",
            "device_runtime": "unknown",
        }


def _pitch(block, depth):
    # C-PC1X-127. The compiler uses a signed byte index into a word table.
    first, last = depth[_signed(block, 25)], depth[_signed(block, 26)]
    return {
        "base_word": 100 * _signed(block, 18) + _signed(block, 19),
        "source1": _source(block[22]),
        "source1_depth_word": depth[_signed(block, 23)],
        "depth_source": _source(block[24]),
        "depth_words": [first, last],
        "depth_difference_word": last - first,
        "source2": _source(block[27]),
    }


def _amplifier(block):
    # C-PC1X-139. The moamp compiler skips +3 and stores a signed depth difference.
    if len(block) != 16 or block[:2] != bytes([82, 1]):
        raise ValueError("Unexpected Primary amplifier block")
    first, last = 200 * _signed(block, 9), 200 * _signed(block, 10)
    return {
        "base_word": 200 * _signed(block, 2),
        "tracking_words": [4 * _signed(block, 4), 200 * _signed(block, 5)],
        "source1": _source(block[6]),
        "source1_depth_word": 200 * _signed(block, 7),
        "depth_source": _source(block[8]),
        "depth_words": [first, last],
        "depth_difference_word": (last - first + 32768) % 65536 - 32768,
        "source2": _source(block[11]),
        "unit": None,
    }


def _keymap_selection(header, keymaps):
    # C-PC1X-134. The paired path starts with +8 and uses +12 on the second voice.
    paired = bool(header[9] & 0x20)
    roles = ["secondary", "primary"] if paired else ["primary"]
    if any(keymaps[role]["resource_name"] is None for role in roles):
        raise ValueError("Unresolved selected keymap")
    return {
        "paired": paired,
        "voice_keymap_ids": [keymaps[role]["id"] for role in roles],
    }


def _envelope(control, raw, levels, times, alternate_times):
    # C-PC1X-133. The compiler retains the time even when it replaces a level.
    if len(control) != 16 or len(raw) != 16 or control[2] not in (0, 1) or raw[1] != 0:
        raise ValueError("Unexpected Primary envelope format")
    copied = control[2] == 0
    segments = []
    for index in range(7):
        level, time = raw[2+2*index:4+2*index]
        compiled = level
        if time == 0:
            if index in (1, 2, 5):
                compiled = segments[-1]["compiled_level_code"]
            elif index == 4:
                compiled = 100
        segment = {
            "level_code": level, "compiled_level_code": compiled, "time_code": time,
            "level_word": levels[compiled] if copied else None,
            "time_word": None, "time_seconds": None,
        }
        if not copied:
            segment["time_path"] = "skipped"
        elif time == 0:
            segment["time_path"] = "zero"
        elif times[time] <= 0:
            segment["time_path"] = "alternate_lookup"
            if time >= len(alternate_times):
                raise ValueError("Unresolved alternate envelope time")
            segment["time_word"] = alternate_times[time]
        else:
            segment["time_path"] = "table"
            segment["time_word"] = times[time]
        segments.append(segment)
    return {"control_code": control[2], "copies_segments": copied, "segments": segments}


def _dsp_modules(image):
    """Resolve the native registration writes after the shared hob initializer."""
    _, records = scan_region(image, 514938, 69130)
    modules = {}
    for record in records:
        if record.family != 98:
            continue
        start = record.address
        entry = start + 4 + int.from_bytes(image.read(start+4, 2), "big")
        name = image.read(start+6, entry-start-6).split(b"\0", 1)[0].decode("ascii")
        for pos in range(entry, start+record.size-7, 2):
            instruction = image.read(pos, 8)
            if instruction[:2] == b"\x4e\x75":
                break
            if instruction[:2] != b"\x41\xfa" or instruction[4:6] != b"\x2b\x48":
                continue
            slot = int.from_bytes(instruction[6:], "big") - 0xfb28
            if 0 <= slot < 512 and slot % 4 == 0:
                modules[slot // 4] = name
    return modules


def _filter_word(algorithm, block):
    if algorithm != 1 or block[1] != 2:
        return None
    return 100 * _signed(block, 2) + _signed(block, 3)


def _filter_modulation(block, table):
    # C-PC1X-143. The zero point is the middle of the signed-index table.
    def depth(pos):
        return table[128 + _signed(block, pos)]

    first, last = depth(9), depth(10)
    return {
        "tracking_words": [2 * _signed(block, 4), depth(5)],
        "source1": _source(block[6]),
        "source1_depth_word": depth(7),
        "depth_source": _source(block[8]),
        "depth_words": [first, last],
        "depth_difference_word": last - first,
        "source2": _source(block[11]),
    }


def _modulated_filter(base, modulation, inputs):
    if len(inputs) != 5 or any(type(x) is not int or not -32768 <= x <= 32767 for x in inputs):
        raise ValueError("Expected five signed 16-bit filter inputs")
    key, velocity, signal, control, second = inputs
    tracking, velocity_scale = modulation["tracking_words"]
    depth = modulation["depth_words"][0] + ((control * modulation["depth_difference_word"]) >> 15)
    depth = (depth + 32768) % 65536 - 32768
    return (base + ((key * tracking) >> 8) + ((velocity * velocity_scale) >> 15)
            + ((signal * modulation["source1_depth_word"]) >> 15) + ((second * depth) >> 15))


def _filter_coefficient(value, table, upper):
    # C-PC1X-137. CPU32 TBLS.W interpolates signed words with an 8-bit fraction.
    bounded = max(-3137, min(upper, value))
    index, fraction = divmod((bounded + 4177) * 4, 256)
    delta = (table[index + 1] - table[index]) * fraction
    rounded = (abs(delta) + 128) // 256
    return table[index] + (-rounded if delta < 0 else rounded)


def _timbre_controls(block, table):
    # C-PC1X-145. A negative byte skips the conditional initialization call.
    if len(block) != 16 or block[0] != 8:
        raise ValueError("Unexpected Primary Timbre block")
    return {
        str(controller): {"code": code, "word_if_initialized": table[code] if code < 128 else None}
        for controller, code in zip((6, 13, 9, 12, 29, 1, 2), block[9:16])
    }


def _program_sources(control, table):
    # C-PC1X-140. External overrides can replace either value at voice startup.
    if len(control) != 32 or control[0] != 0x41 or max(control[6], control[10]) > 127:
        raise ValueError("Unexpected Primary Program controls")
    a, b = control[6], control[10]
    return {
        "control_codes": [a, b],
        "words_without_external_override": {
            "10": table[127-a], "11": table[a], "12": table[127-b], "13": table[b],
        },
    }


def _expanded_blocks(body, layer):
    # C-PC1X-148. The first two bytes of the compact layer header are absent.
    if len(body) != 1218 or body[0] != 8 or body[40] != 65:
        raise ValueError("Unsupported expanded Program layout")
    if type(layer) is not int or not 1 <= layer <= 4:
        raise ValueError("Expected layer 1 through 4")
    start = 290 + (layer-1)*232
    buf = body[start:start+232]
    tags = {9: bytes([9, 0]) + buf[:14]}
    empty = []
    for tag, pos, size in (
        (24, 38, 4), (25, 42, 4), (20, 46, 8), (21, 54, 8),
        (26, 62, 4), (27, 66, 4), (32, 70, 16), (33, 102, 16),
        (64, 150, 32), (80, 182, 16), (81, 198, 16), (82, 214, 16),
    ):
        block = buf[pos:pos+size]
        if block[0] != tag:
            raise ValueError("Unexpected expanded layer tag")
        if tag in (24, 25, 20, 21, 26, 27) and not any(block[1:]):
            empty.append(tag)
        else:
            tags[tag] = block
    return tags, empty


def _shape_coefficient(value, table):
    # C-PC1X-150. TBLS.W interpolates after clamping the modulated value.
    index, fraction = divmod(max(0, min(4000, value)) * 16, 256)
    delta = (table[index + 1] - table[index]) * fraction
    rounded = (abs(delta) + 128) // 256
    return table[index] + (-rounded if delta < 0 else rounded)


def _shape_modulation(block, table):
    # PC1X-210. The signed depth table is indexed around its midpoint.
    def depth(pos):
        return table[128 + _signed(block, pos)]

    first, last = depth(9), depth(10)
    return {
        "tracking_word": _signed(block, 4),
        "tracking_aux_word": block[15] << 8,
        "velocity_word": depth(5),
        "source1": _source(block[6]),
        "source1_depth_word": depth(7),
        "depth_source": _source(block[8]),
        "depth_words": [first, last],
        "depth_difference_word": (last - first + 32768) % 65536 - 32768,
        "source2": _source(block[11]),
    }


class PrimaryLayerDecoder(LfoDecoder):
    """Static resources and compiler inputs, scoped to the pinned Primary bank."""

    def __init__(self, data, provenance):
        super().__init__(data, provenance)
        self._firmware_data = data
        self._fun20_simulator = None
        self._fun_update_simulator = None
        image = Image(data, 0)
        self.dsp_modules = _dsp_modules(image)
        _, factory = scan_region(image, 589856, len(data)-589856, header_size=0)
        self.velocity_curves = {}
        for record in factory:
            if record.family != 104:
                continue
            start = record.address + 4 + int.from_bytes(data[record.address+4:record.address+6], "big")
            if start < record.address + 6 or start + 8 > record.address + record.size or record.ident in self.velocity_curves:
                raise ValueError("Invalid velocity curve resource")
            self.velocity_curves[record.ident] = _velocity_curve(data[start:start+8])
        if set(self.velocity_curves) != set(range(1, 11)):
            raise ValueError("Unexpected velocity curve directory")
        _, configuration = scan_region(image, 514938, 69130)
        self.factory_velocity_curve = _factory_velocity_selector(data, configuration, self.velocity_curves)
        self.resources = {
            r.ident: data[r.address+6:r.address+r.size].split(b"\0", 1)[0].decode("ascii")
            for r in factory if r.family == 133
        }
        if len(self.resources) != 355 or self.algorithms != {1, 2, 3, 4}:
            raise ValueError("Unexpected resource directory")
        # Indexed around a signed zero point, with two bytes per entry.
        self.depth = {
            i: int.from_bytes(data[92604+2*i:92606+2*i], "big", signed=True)
            for i in range(-128, 128)
        }
        self.levels = self._words(data, 0x284bc)
        self.times = self._words(data, 0x282bc)
        self.alternate_times = tuple(
            int.from_bytes(data[i:i+2], "big", signed=True)
            for i in range(542292, 542302, 2)
        )
        self.filter_tables = (self._words(data, 0x1e98e), self._words(data, 0x10588))
        self.filter_depth = self._words(data, 0x25cbc)
        self.shape_values = self._words(data, 0x29586)
        self.shape_coefficients = self._words(data, 0x1e5c6)
        self.shape_depth = self._words(data, 0x29786)
        if any(set(blocks) != {8, 0x41} for blocks in self.program_controls):
            raise ValueError("Unexpected Primary Program control count")
        self.source_table = self._words(data, 0x3c748)[:128]
        self.timbre_table = self._words(data, 65536 + 215648)[:128]
        self.constant_sources = _constant_sources(data)
        self.update_only_constants = _update_only_constants(data)
        self.note_on_cell_offsets = _note_on_cell_offsets(data, self.update_only_constants)

    @staticmethod
    def _words(data, address):
        start = address - 65536
        return [
            int.from_bytes(data[i:i+2], "big", signed=True)
            for i in range(start, start+512, 2)
        ]

    def decode(self, program, layer, *, include_fun=True, filter_inputs=None):
        result = super().decode(program, layer, include_fun=include_fun)
        tags = self.programs[program-1][layer-1]
        return self._decode_layer(result, tags, self.program_controls[program-1], filter_inputs)

    def decode_frame(self, frame, layer, *, filter_inputs=None):
        name, body = verified_program(frame)
        if name not in ("Solar Lead", "Piano & Strings"):
            raise ValueError("Program outside the verified expanded layout")
        program = self.program_names.index(name) + 1
        tags, empty = _expanded_blocks(body, layer)
        result = self._decode_modulation(program, layer, tags, True)
        result.update(source="observed_program", program_name=name, descriptor_os=result.pop("os"))
        for tag in empty:
            item = f"lfo{tag-19}" if tag in (20, 21) else f"fun{tag-23}"
            result[item] = {"status": "empty_or_absent"}
        return self._decode_layer(result, tags, {8: body[:16], 65: body[40:72]}, filter_inputs)

    def _decode_layer(self, result, tags, controls, filter_inputs):
        if not {9, 32, 33, 64, 80, 81, 82} <= tags.keys():
            raise ValueError("Missing Primary layer blocks")
        block = tags[64]
        algorithm = block[30]
        if algorithm not in self.algorithms:
            raise ValueError("Unresolved algorithm resource")
        result["limits"] = _ranges(tags[9])
        result["algorithm_id"] = algorithm
        result["pitch"] = _pitch(block, self.depth)
        result["program_sources"] = _program_sources(controls[0x41], self.source_table)
        result["timbre_controls"] = _timbre_controls(controls[8], self.timbre_table)
        result["amplifier"] = _amplifier(tags[82])
        result["envelope"] = _envelope(tags[32], tags[33], self.levels, self.times,
                                       self.alternate_times)
        result["keymaps"] = {}
        for role, pos in (("primary", 12), ("secondary", 8)):
            code = int.from_bytes(block[pos:pos+2], "big")
            result["keymaps"][role] = {"id": code, "resource_name": self.resources.get(code)}
        result["keymap_selection"] = _keymap_selection(tags[9], result["keymaps"])
        codes = [tags[t][1] for t in (80, 81, 82)]
        shape_modulation = _shape_modulation(tags[81], self.shape_depth) if codes[1] == 19 else None
        base = _filter_word(algorithm, tags[80])
        coefficients = None
        modulation = None
        if base is not None:
            modulation = _filter_modulation(tags[80], self.filter_depth)
            coefficients = [
                _filter_coefficient(base, table, limit)
                for table, limit in zip(self.filter_tables, (7370, 7846))
            ]
        result["dsp_candidates"] = {
            "function_codes": codes,
            "native_modules": [self.dsp_modules.get(code) for code in codes],
            "shape_base_word": self.shape_values[tags[81][2]] if codes[1] == 19 else None,
            "shape_modulation": shape_modulation,
            "shape_coefficient_zero_modulation": (
                _shape_coefficient(self.shape_values[tags[81][2]], self.shape_coefficients)
                if codes[1] == 19 else None
            ),
            "filter_base_word": base,
            "filter_modulation": modulation,
            "filter_coefficients_zero_modulation": coefficients,
            "filter_coarse_raw": tags[80][2],
            "filter_coarse_unit": None,
        }
        sources = [result["pitch"], result["amplifier"]]
        if modulation is not None:
            sources.append(modulation)
        if shape_modulation is not None:
            sources.append(shape_modulation)
        used = set()
        initial_words = result["program_sources"]["words_without_external_override"]
        for group in sources:
            for name in ("source1", "depth_source", "source2"):
                source = group[name]
                code = source["code"]
                used.add(code)
                _attach_program_initial(source, initial_words)
                _attach_phase_constant(source, self.update_only_constants, self.note_on_cell_offsets)
                if code in self.constant_sources:
                    source["constant_word"] = self.constant_sources[code]
                    source["meaning"] = "constant" if self.constant_sources[code] else "constant_zero"
        for name in ("lfo1", "lfo2"):
            if "source_code" in result[name]:
                code = result[name]["source_code"]
                used.add(code)
                result[name]["source_detail"] = _modulation_source(code, self.constant_sources)
                _attach_program_initial(result[name]["source_detail"], initial_words)
                _attach_phase_constant(result[name]["source_detail"], self.update_only_constants, self.note_on_cell_offsets)
        for name in ("fun1", "fun2", "fun3", "fun4"):
            item = result.get(name, {})
            _attach_fun_update(item)
            codes = item.get("input_codes", [])
            used.update(codes)
            if "input_codes" in item:
                item["input_details"] = [_modulation_source(code, self.constant_sources) for code in codes]
                for source in item["input_details"]:
                    _attach_program_initial(source, initial_words)
                    _attach_phase_constant(source, self.update_only_constants, self.note_on_cell_offsets)
        result["constant_source_words"] = {
            str(code): self.constant_sources[code] for code in sorted(used)
            if code in self.constant_sources
        }
        result["controller_source_cells"] = [
            code for code in sorted(used)
            if code in (1, 2, 3, 4, 9) or 12 <= code <= 31
        ]
        if filter_inputs is not None:
            if modulation is None:
                raise ValueError("Filter simulation requires algorithm 1 and selector 2")
            value = _modulated_filter(base, modulation, filter_inputs)
            result["filter_simulation"] = {
                "inputs": list(filter_inputs),
                "word_before_clamp": value,
                "coefficients": [
                    _filter_coefficient(value, table, limit)
                    for table, limit in zip(self.filter_tables, (7370, 7846))
                ],
            }
        return result

    def simulate_velocity(self, limits, curve_id, input_value):
        if curve_id not in self.velocity_curves or not 0 <= input_value <= 127:
            raise ValueError("Unknown curve or velocity input outside 0..127")
        mapped = self.velocity_curves[curve_id][input_value]
        velocity_class = mapped >> 4 if mapped else None
        low, high = limits["velocity_class"]
        return {
            "curve_id": curve_id, "curve_selection": "explicit_simulation_only",
            "input_origin": "unknown", "input": input_value,
            "mapped_value": mapped, "velocity_class": velocity_class,
            "passes_velocity_class_check": low <= velocity_class <= high if velocity_class is not None else None,
            "other_layer_guards_and_audibility": "unknown",
        }

    def simulate_factory_velocity(self, limits, input_value):
        result = self.simulate_velocity(limits, self.factory_velocity_curve, input_value)
        result["curve_selection"] = "factory_configuration_simulation_only"
        result["active_on_device"] = "unknown"
        return result

    def simulate_program_overrides(self, input_a, input_b):
        # C-PC1X-140/161: caller supplies both values under an active override flag.
        if any(type(value) is not int or not 0 <= value <= 127 for value in (input_a, input_b)):
            raise ValueError("Program override inputs must be integers in 0..127")
        t = self.source_table
        return {
            "assumption": "override_flag_active_with_explicit_values",
            "input_origin": "unknown",
            "runtime_value": "unknown",
            "input_codes": [input_a, input_b],
            "source_words": {
                "10": t[127-input_a], "11": t[input_a],
                "12": t[127-input_b], "13": t[input_b],
            },
        }

    def simulate_fun_initial(self, layer, number, input_a, input_b, input_b_low=None):
        """Select a verified initial-handler simulation; no device state is inferred."""
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        item = layer.get(f"fun{number}", {})
        code = item.get("function_code") if isinstance(item, dict) else None
        if type(code) is not int:
            raise ValueError("FUN is absent or has an invalid function code")
        if input_b_low is not None and code != 55:
            raise ValueError("B low word is only supported for function 55")
        if code == 1:
            method = self.simulate_fun1_initial
        elif code in (2, 3, 4):
            method = self.simulate_fun_arithmetic_initial
        elif code == 9:
            method = self.simulate_fun9_initial
        elif code == 61:
            method = self.simulate_fun61_initial
        elif code in (22, 64, 70):
            method = self.simulate_fun_initial_extra
        elif code in (18, 37, 41, 43):
            method = self.simulate_fun_comparison_initial
        elif code in (6, 39, 42, 63, 69):
            method = self.simulate_fun_remaining_initial
        elif code in (31, 32, 68):
            method = self.simulate_fun_nonlinear_initial
        elif code == 20:
            method = self.simulate_fun20_initial
        elif code == 55:
            return self.simulate_fun55_initial(layer, number, input_a, input_b, input_b_low)
        else:
            raise ValueError("FUN initial simulation is not supported for this function")
        return method(layer, number, input_a, input_b)

    def simulate_fun1_initial(self, layer, number, input_a, input_b):
        # C-PC1X-191: overflow handling is asymmetric at the negative edge.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code != 1:
            raise ValueError("FUN simulation requires a present function 1")
        result = input_a + input_b
        if result > 32767:
            result = 32767
        elif result < -32768:
            result = -32767
        return {
            "fun": number, "function_code": 1,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": result, "initial_low_word": None,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_arithmetic_initial(self, layer, number, input_a, input_b):
        # C-PC1X-195: shifts occur separately before addition.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (2, 3, 4):
            raise ValueError("FUN simulation requires a present function 2, 3 or 4")
        result = input_a - input_b if code == 2 else input_a // 2 + (input_b // 2 if code == 3 else input_b)
        if result > 32767:
            result = 32767
        elif result < -32768:
            result = -32767
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": result, "initial_low_word": None,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun9_initial(self, layer, number, input_a, input_b):
        # C-PC1X-194: signed 16-bit product doubled with 32-bit wraparound.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code != 9:
            raise ValueError("FUN simulation requires a present function 9")
        result = (2 * input_a * input_b) & 0xffffffff
        high = result >> 16
        return {
            "fun": number, "function_code": 9,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": high - 65536 if high >= 32768 else high,
            "initial_low_word": result & 0xffff, "branch_activation": "unknown",
            "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_initial_extra(self, layer, number, input_a, input_b):
        # C-PC1X-196: 22/70 write zero; 64 rectifies a signed difference.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (22, 64, 70):
            raise ValueError("FUN simulation requires a present function 22, 64 or 70")
        difference = input_a - input_b
        result = min(32767, max(0, difference)) if code == 64 else 0
        low = 0 if code in (22, 70) or difference < 0 else None
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": result, "initial_low_word": low,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_comparison_initial(self, layer, number, input_a, input_b):
        # C-PC1X-197: comparisons are signed; XOR uses the 16-bit patterns.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (18, 37, 41, 43):
            raise ValueError("FUN simulation requires a present function 18, 37, 41 or 43")
        low = None
        if code == 18:
            high = min(input_a, input_b)
        elif code == 37:
            high = (input_a & 0xffff) ^ (input_b & 0xffff)
            if high >= 32768:
                high -= 65536
        else:
            condition = input_a >= 16384 and input_b >= 16384 if code == 41 else input_b >= input_a
            high, low = (32767 if condition else 0), 0
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": high, "initial_low_word": low,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_remaining_initial(self, layer, number, input_a, input_b):
        # C-PC1X-198: division truncates toward zero; products wrap at 32 bits.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (6, 39, 42, 63, 69):
            raise ValueError("FUN simulation requires a present function 6, 39, 42, 63 or 69")
        if code == 6:
            numerator = input_a + 2 * input_b
            high = (abs(numerator) // 3) * (-1 if numerator < 0 else 1)
            low = (numerator - 3 * high) & 0xffff
        elif code == 39:
            raw = (16 * input_a * input_b) & 0xffffffff
            high, low = raw >> 16, raw & 0xffff
            if high >= 32768:
                high -= 65536
        elif code == 42:
            high, low = (32767 if input_a >= 16384 or input_b >= 16384 else 0), 0
        else:
            pass_b = input_a >= 16384 if code == 63 else input_a < 16384
            high, low = (input_b, None) if pass_b else (0, 0)
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": high, "initial_low_word": low,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_nonlinear_initial(self, layer, number, input_a, input_b):
        # C-PC1X-199: 31/32 wrap the input sum; 68 rectifies a biased difference.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (31, 32, 68):
            raise ValueError("FUN simulation requires a present function 31, 32 or 68")
        if code in (31, 32):
            x = (input_a + input_b + (16384 if code == 32 else 0)) & 0xffff
            if x >= 32768:
                x -= 65536
            factor = 32767 - x if x >= 0 else x + 32768
            raw = (8 * x * factor) & 0xffffffff
            high, low = raw >> 16, raw & 0xffff
            if high >= 32768:
                high -= 65536
        else:
            difference = input_a - input_b
            high = max(0, min(32767, difference) - 8192)
            low = 0 if difference < 8192 else None
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": high, "initial_low_word": low,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun55_initial(self, layer, number, input_a, input_b, input_b_low):
        # C-PC1X-199: the source is a longword; its lower half must be supplied.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        if type(input_b_low) is not int or not 0 <= input_b_low <= 65535:
            raise ValueError("FUN 55 requires an explicit B low word in 0..65535")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code != 55:
            raise ValueError("FUN simulation requires a present function 55")
        return {
            "fun": number, "function_code": 55,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "input_b_low_word": input_b_low,
            "initial_high_word_signed": input_b, "initial_low_word": input_b_low,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun20_initial(self, layer, number, input_a, input_b):
        # C-PC1X-201: callback table is initialized and executed in scratch.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code != 20:
            raise ValueError("FUN simulation requires a present function 20")
        if self._fun20_simulator is None:
            from tools.pc1x_discovery.pc1x_fun20_simulator import Fun20Simulator
            self._fun20_simulator = Fun20Simulator(self._firmware_data)
        high = self._fun20_simulator.initial_high_word(input_a, input_b)
        return {
            "fun": number, "function_code": 20,
            "assumption": "isolated_callback_initializer_and_selected_handler_run",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": high, "initial_low_word": None,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun22_step(self, layer, number, input_a, input_b, previous):
        # C-PC1X-202: one callback update with explicit source words and accumulator.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        if type(previous) is not int or not 0 <= previous <= 0xffffffff:
            raise ValueError("FUN accumulator must be an unsigned 32-bit integer")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code != 22:
            raise ValueError("FUN simulation requires a present function 22")
        high = previous >> 16
        high = high - 65536 if high >= 32768 else high
        difference = input_b - high
        if difference > 32767:
            difference = 32767
        elif difference < -32768:
            difference = -32767
        result = (previous + 2 * input_a * difference) & 0xffffffff
        result_high = result >> 16
        return {
            "fun": number, "function_code": 22,
            "assumption": "selected_callback_runs_with_supplied_pointers_and_state",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "previous_accumulator": previous, "result_accumulator": result,
            "result_high_word_signed": result_high - 65536 if result_high >= 32768 else result_high,
            "result_low_word": result & 0xffff, "branch_activation": "unknown",
            "frequency_hz": None, "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_update(self, layer, number, input_a, input_b, previous):
        # C-PC1X-204: callback execution is isolated, not proof of device activation.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        if type(previous) is not int or not 0 <= previous <= 0xffffffff:
            raise ValueError("FUN accumulator must be an unsigned 32-bit integer")
        item = layer.get(f"fun{number}", {})
        code = item.get("function_code") if isinstance(item, dict) else None
        if type(code) is int and code == 22:
            step = self.simulate_fun22_step(layer, number, input_a, input_b, previous)
            return {
                "fun": number, "function_code": 22,
                "assumption": step["assumption"], "input_origin": "hypothetical",
                "input_words_signed": [input_a, input_b], "previous_accumulator": previous,
                "result_high_word_signed": step["result_high_word_signed"],
                "result_low_word": step["result_low_word"], "result_known_bits": 0xffffffff,
                "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
            }
        if type(code) is int and code == 20:
            initial = self.simulate_fun20_initial(layer, number, input_a, input_b)
            return {
                "fun": number, "function_code": 20,
                "assumption": "update_equivalent_to_isolated_initial_handler",
                "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
                "previous_accumulator": previous,
                "result_high_word_signed": initial["initial_high_word_signed"],
                "result_low_word": None, "result_known_bits": 0xffff0000,
                "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
            }
        from tools.pc1x_discovery.pc1x_fun_update_simulator import SUPPORTED, FunUpdateSimulator
        if type(code) is not int or code not in SUPPORTED:
            raise ValueError("FUN update is not supported for this function")
        if self._fun_update_simulator is None:
            self._fun_update_simulator = FunUpdateSimulator(self._firmware_data)
        high, low, known_bits = self._fun_update_simulator.update(code, input_a, input_b, previous)
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_callback_runs_with_supplied_pointers_and_state",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "previous_accumulator": previous, "result_high_word_signed": high,
            "result_low_word": low, "result_known_bits": known_bits,
            "branch_activation": "unknown", "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun_gate_step(self, layer, number, state, input_a, input_b, input_b_low, held):
        # C-PC1X-207: the two continuations use hysteresis and may copy all of B.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if type(state) is not int or state not in (0, 1):
            raise ValueError("FUN state must be 0 (low) or 1 (high)")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        if type(input_b_low) is not int or not 0 <= input_b_low <= 65535:
            raise ValueError("FUN B low word must be an unsigned 16-bit integer")
        if type(held) is not int or not 0 <= held <= 0xffffffff:
            raise ValueError("FUN held value must be an unsigned 32-bit integer")
        code = layer.get(f"fun{number}", {}).get("function_code")
        if type(code) is not int or code not in (61, 63, 69):
            raise ValueError("FUN simulation requires a present function 61, 63 or 69")
        new_state = 1 if state == 0 and input_a >= 20480 else 0 if state == 1 and input_a <= 12288 else state
        if code == 61:
            copied = state == 0 and input_a >= 20480
        elif code == 63:
            copied = state == 1 or input_a >= 20480
        else:
            copied = state == 0 or input_a <= 12288
        result = ((input_b & 0xffff) << 16 | input_b_low) if copied else held
        high = result >> 16
        return {
            "fun": number, "function_code": code,
            "assumption": "selected_continuation_runs_with_supplied_pointers_and_state",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "input_b_low_word": input_b_low, "previous_state": state, "new_state": new_state,
            "previous_accumulator": held, "copied_second_input": copied,
            "result_accumulator": result, "result_high_word_signed": high - 65536 if high >= 32768 else high,
            "result_low_word": result & 0xffff, "branch_activation": "unknown",
            "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun61_initial(self, layer, number, input_a, input_b):
        # C-PC1X-167: only the high word of the initial write is resolved.
        if type(number) is not int or not 1 <= number <= 4:
            raise ValueError("FUN number must be an integer in 1..4")
        if any(type(value) is not int or not -32768 <= value <= 32767 for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        item = layer.get(f"fun{number}", {})
        if item.get("function_code") != 61:
            raise ValueError("FUN simulation requires a present function 61")
        return {
            "fun": number, "function_code": 61,
            "assumption": "selected_fun_initial_handler_runs",
            "input_origin": "hypothetical", "input_words_signed": [input_a, input_b],
            "initial_high_word_signed": input_b if input_a >= 16384 else 0,
            "initial_low_word": None, "branch_activation": "unknown",
            "later_behavior": "unknown", "runtime_value": "unknown",
        }

    def simulate_fun61_step(self, layer, number, state, input_a, input_b, held):
        # C-PC1X-168: simulate one continuation with explicitly assumed pointers.
        self.simulate_fun61_initial(layer, number, input_a, input_b)
        if type(state) is not int or state not in (0, 1):
            raise ValueError("FUN state must be 0 (low) or 1 (high)")
        if type(held) is not int or not -32768 <= held <= 32767:
            raise ValueError("FUN held word must be a signed 16-bit integer")
        copied = state == 0 and input_a >= 20480
        new_state = 1 if copied else 0 if state == 1 and input_a <= 12288 else state
        return {
            "fun": number, "function_code": 61,
            "assumption": "selected_continuation_runs_and_pointers_match_inputs",
            "input_origin": "hypothetical", "previous_state": state,
            "input_words_signed": [input_a, input_b], "held_high_word_signed": held,
            "new_state": new_state, "copied_second_input": copied,
            "result_high_word_signed": input_b if copied else held,
            "result_low_word": None, "branch_activation": "unknown",
            "runtime_value": "unknown",
        }

    def compare_program_overrides(self, layer, input_a, input_b):
        simulation = self.simulate_program_overrides(input_a, input_b)
        initial = layer["program_sources"]["words_without_external_override"]
        sources = []
        for name in ("pitch", "amplifier"):
            sources.extend((f"{name}.{key}", layer[name][key])
                           for key in ("source1", "depth_source", "source2"))
        for name in ("filter_modulation", "shape_modulation"):
            group = layer["dsp_candidates"][name]
            if group is not None:
                sources.extend((f"dsp_candidates.{name}.{key}", group[key])
                               for key in ("source1", "depth_source", "source2"))
        for name in ("lfo1", "lfo2"):
            if "source_detail" in layer[name]:
                sources.append((f"{name}.source_detail", layer[name]["source_detail"]))
        for name in ("fun1", "fun2", "fun3", "fun4"):
            for index, source in enumerate(layer.get(name, {}).get("input_details", [])):
                sources.append((f"{name}.input_details[{index}]", source))
        references = []
        for path, source in sources:
            code = str(source["code"])
            if code not in simulation["source_words"]:
                continue
            before, after = initial[code], simulation["source_words"][code]
            references.append({
                "path": path, "source_code": source["code"],
                "initial_word_without_override": before, "hypothetical_word": after,
                "changed": before != after, "branch_activation": "unknown",
            })
        simulation["source_references"] = references
        return simulation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=int, nargs="?")
    parser.add_argument("layer", type=int)
    parser.add_argument("--program-file", type=Path, help="inspect a supported expanded Program frame")
    parser.add_argument("--filter-inputs", type=int, nargs=5,
                        metavar=("KEY", "VELOCITY", "SOURCE1", "DEPTH", "SOURCE2"),
                        help="simulate signed internal words for the f2plp callback")
    velocity = parser.add_mutually_exclusive_group()
    velocity.add_argument("--velocity-curve", type=int, nargs=2, metavar=("CURVE_ID", "INPUT"),
                          help="simulate a selected factory curve and input, without assuming MIDI origin")
    velocity.add_argument("--factory-velocity", type=int, metavar="INPUT",
                          help="simulate the factory configuration, not the current device state")
    parser.add_argument("--program-source-override", type=int, nargs=2, metavar=("A", "B"),
                        help="simulate explicitly supplied Program override inputs")
    parser.add_argument("--fun-initial", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="simulate function 61 initial high word with hypothetical signed inputs")
    parser.add_argument("--fun-sum", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="simulate function 1 initial high word with hypothetical signed inputs")
    parser.add_argument("--fun-product", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="simulate function 9 initial 32-bit word with hypothetical signed inputs")
    parser.add_argument("--fun-arithmetic", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="simulate function 2, 3 or 4 initial high word with hypothetical signed inputs")
    parser.add_argument("--fun-initial-extra", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="simulate function 22, 64 or 70 initial result with hypothetical signed inputs")
    parser.add_argument("--fun-simulate", type=int, nargs=3, metavar=("FUN", "A", "B"),
                        help="select a verified FUN initial simulation with hypothetical signed inputs")
    parser.add_argument("--fun-b-low", type=int, metavar="WORD",
                        help="explicit hypothetical low word of input B for function 55")
    parser.add_argument("--fun-lowpass-step", type=int, nargs=4, metavar=("FUN", "A", "B", "STATE"),
                        help="simulate one function 22 update with hypothetical signed inputs and unsigned state")
    parser.add_argument("--fun-update", type=int, nargs=4, metavar=("FUN", "A", "B", "STATE"),
                        help="replay one verified FUN update with hypothetical signed inputs and unsigned state")
    parser.add_argument("--fun-gate-step", type=int, nargs=6, metavar=("FUN", "MODE", "A", "B", "BLOW", "HELD"),
                        help="simulate one function 61, 63 or 69 transition with explicit hypothetical state")
    parser.add_argument("--fun-step", type=int, nargs=5, metavar=("FUN", "STATE", "A", "B", "HELD"),
                        help="simulate one function 61 continuation; state 0=low, 1=high")
    root = Path.home() / "AppData/Local/Pc1xResearch"
    parser.add_argument("--image", type=Path, default=root / "PC1X-153/firmware.bin")
    add_layout_options(parser, root)
    args = parser.parse_args()
    if args.factory_only and args.program_file is not None:
        parser.error("--program-file requires provenance")
    if args.fun_b_low is not None and args.fun_simulate is None:
        parser.error("--fun-b-low requires --fun-simulate for function 55")
    try:
        provenance = None if args.factory_only else args.provenance.read_bytes()
        reader = PrimaryLayerDecoder(args.image.read_bytes(), provenance)
        if args.program_file is not None:
            if args.program is not None:
                parser.error("Use a Program number or --program-file")
            result = reader.decode_frame(args.program_file.read_bytes(), args.layer,
                                         filter_inputs=args.filter_inputs)
        else:
            result = reader.decode(args.program, args.layer, filter_inputs=args.filter_inputs)
        if args.velocity_curve is not None:
            result["velocity_simulation"] = reader.simulate_velocity(result["limits"], *args.velocity_curve)
        elif args.factory_velocity is not None:
            result["velocity_simulation"] = reader.simulate_factory_velocity(result["limits"], args.factory_velocity)
        if args.program_source_override is not None:
            result["program_source_override_simulation"] = reader.compare_program_overrides(
                result, *args.program_source_override)
        if args.fun_initial is not None:
            result["fun_initial_simulation"] = reader.simulate_fun61_initial(result, *args.fun_initial)
        if args.fun_sum is not None:
            result["fun_sum_simulation"] = reader.simulate_fun1_initial(result, *args.fun_sum)
        if args.fun_product is not None:
            result["fun_product_simulation"] = reader.simulate_fun9_initial(result, *args.fun_product)
        if args.fun_arithmetic is not None:
            result["fun_arithmetic_simulation"] = reader.simulate_fun_arithmetic_initial(
                result, *args.fun_arithmetic)
        if args.fun_initial_extra is not None:
            result["fun_initial_extra_simulation"] = reader.simulate_fun_initial_extra(
                result, *args.fun_initial_extra)
        if args.fun_simulate is not None:
            result["fun_simulation"] = reader.simulate_fun_initial(result, *args.fun_simulate, args.fun_b_low)
        if args.fun_lowpass_step is not None:
            result["fun_lowpass_step_simulation"] = reader.simulate_fun22_step(result, *args.fun_lowpass_step)
        if args.fun_update is not None:
            result["fun_update_simulation"] = reader.simulate_fun_update(result, *args.fun_update)
        if args.fun_gate_step is not None:
            result["fun_gate_step_simulation"] = reader.simulate_fun_gate_step(result, *args.fun_gate_step)
        if args.fun_step is not None:
            result["fun_step_simulation"] = reader.simulate_fun61_step(result, *args.fun_step)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
