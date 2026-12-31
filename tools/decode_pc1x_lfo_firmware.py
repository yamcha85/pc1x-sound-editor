"""Read static modulation inputs of a pinned PC1X OS 1.01 Primary layer.

Example: python -m tools.decode_pc1x_lfo_firmware 81 1
Add --fun to include all four FUN blocks.
"""
import argparse
import hashlib
import json
from pathlib import Path

from tools.decode_pc1x_fx_firmware import SHA256 as FACTORY_101_SHA256
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance
from tools.pc1x_discovery.pc1x_rom_loader import scan_region, walk_program_tags
from tools.pc1x_discovery.preset_alignment import primary_records

LFO_TAGS = (0x14, 0x15)
FUN_TAGS = (0x18, 0x19, 0x1A, 0x1B)


def _layers(record, sizes, program_controls=None):
    start = 4 + int.from_bytes(record[4:6], "big")
    sections, terminator = walk_program_tags(record, start, sizes)
    if terminator is None or len(record) - terminator not in (1, 2):
        raise ValueError("Invalid Primary tag chain")
    layers = []
    for pos, tag in sections:
        if tag in (8, 0x41) and program_controls is not None:
            if tag in program_controls:
                raise ValueError("Duplicate Program control block")
            program_controls[tag] = record[pos:pos+sizes[tag]]
        if tag == 9:
            layers.append({tag: record[pos:pos+sizes[tag]]})
        elif layers and tag in (0x20, 0x21, 0x40, 0x50, 0x51, 0x52):
            if tag in layers[-1]:
                raise ValueError("Duplicate layer block")
            layers[-1][tag] = record[pos:pos+sizes[tag]]
        elif layers and tag in LFO_TAGS + FUN_TAGS:
            width = 8 if tag in LFO_TAGS else 4
            if tag in layers[-1] or sizes[tag] != width:
                raise ValueError("Invalid modulation tag geometry")
            layers[-1][tag] = record[pos:pos+width]
    if not 1 <= len(layers) <= 4:
        raise ValueError("Invalid Primary layer count")
    return layers


def _decode_tag(raw, shapes, rate_words):
    if raw is None:
        return {"status": "absent"}
    if len(raw) != 8 or raw[0] not in LFO_TAGS:
        raise ValueError("Invalid LFO tag")
    source, first, second, phase, shape = raw[2:7]
    if shape not in shapes or max(first, second) >= len(rate_words):
        raise ValueError("Unresolved LFO resource or rate")
    low, high = rate_words[first], rate_words[second]
    difference = high - low
    return {
        "status": "conditional" if raw[0] == 0x15 else "static",
        "source_code": source,
        "source_meaning": "unknown",
        "shape_code": shape,
        "shape_name": shapes[shape],
        "phase_code": phase,
        "phase_word": (phase & 3) << 14,
        "rate_codes": [first, second],
        "rate_words_signed": [low, high],
        "compiled_difference_word": (difference + int(difference > 0)) & 0xFFFF,
        "frequency_hz": None,
    }


def _decode_fun(raw, functions):
    if raw is None:
        return {"status": "absent"}
    if len(raw) != 4 or raw[0] not in FUN_TAGS:
        raise ValueError("Invalid FUN tag")
    tag, code, a, b = raw
    if code not in functions:
        raise ValueError("Unresolved FUN resource")
    return {
        "status": "conditional" if tag in (0x19, 0x1B) else "static",
        "function_code": code,
        "function_name": functions[code],
        "input_codes": [a, b],
        "compiled_selectors": [a << 3, b << 3],
        "source_meaning": "unknown",
    }


# PC1X-064 widths restricted to tags present in the pinned Primary bank.
PRIMARY_WIDTHS = {
    16: (8, 9, 32, 33, 34, 35, 39, 80, 81, 82),
    8: (16, 17, 20, 21, 104, 105, 106),
    4: (24, 25, 26, 27),
    32: (64, 65),
}


def add_layout_options(parser, root):
    layout = parser.add_mutually_exclusive_group()
    layout.add_argument("--factory-only", action="store_true",
                        help="Use the published Primary layout for the pinned OS 1.01 image")
    layout.add_argument("--provenance", type=Path, default=root / "PC1X-064/object-provenance-final.json")


class LfoDecoder:
    """C-PC1X-117 through 121. LFO2 values describe the shared branch only."""

    def __init__(self, data, provenance):
        if hashlib.sha256(data).hexdigest() != FACTORY_101_SHA256:
            raise ValueError("Expected PC1X-153 OS 1.01 image")
        if provenance is None:
            sizes = {tag: width for width, tags in PRIMARY_WIDTHS.items() for tag in tags}
        else:
            loader = verify_provenance(provenance)["details"]["native_loader"]
            sizes = {int(tag): width for tag, width in loader["initialized_tag_sizes"].items()}
        records = primary_records(data)
        self.program_names = tuple(name.decode("ascii") for name in records)
        self.program_controls = [{} for _ in records]
        self.programs = [
            _layers(record, sizes, controls)
            for record, controls in zip(records.values(), self.program_controls)
        ]
        _, records = scan_region(Image(data, 0), 514938, 69130)
        self.algorithms = {r.ident for r in records if r.family == 102}
        self.shapes = {
            r.ident: data[r.address+6:r.address+r.size].split(b"\0", 1)[0].decode("ascii")
            for r in records if r.family == 114
        }
        if len(self.shapes) != 45:
            raise ValueError("Unexpected LFO shape directory")
        # C-PC1X-122: family 115 spans three chunks in the same region.
        self.functions = {
            r.ident: data[r.address+6:r.address+r.size].split(b"\0", 1)[0].decode("ascii")
            for r in records if r.family == 115
        }
        if len(self.functions) != 52:
            raise ValueError("Unexpected FUN directory")
        self.rates = tuple(
            int.from_bytes(data[i:i+2], "big", signed=True)
            for i in range(97468, 97468+2*187, 2)
        )

    def decode(self, program, layer, *, include_fun=False):
        if type(program) is not int or not 1 <= program <= len(self.programs):
            raise ValueError("Expected a Primary Program number from 1 to 128")
        layers = self.programs[program-1]
        if type(layer) is not int or not 1 <= layer <= len(layers):
            raise ValueError("Layer unavailable in the selected Program")
        tags = layers[layer-1]
        return self._decode_modulation(program, layer, tags, include_fun)

    def _decode_modulation(self, program, layer, tags, include_fun):
        result = {
            "os": "1.01", "program": program, "layer": layer,
            "source": "firmware_static", "editing_authorized": False,
            "lfo1": _decode_tag(tags.get(0x14), self.shapes, self.rates),
            "lfo2": _decode_tag(tags.get(0x15), self.shapes, self.rates),
        }
        if include_fun:
            for number, tag in enumerate(FUN_TAGS, 1):
                result[f"fun{number}"] = _decode_fun(tags.get(tag), self.functions)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=int)
    parser.add_argument("layer", type=int)
    parser.add_argument("--fun", action="store_true", help="Include FUN1 through FUN4")
    root = Path.home() / "AppData/Local/Pc1xResearch"
    parser.add_argument("--image", type=Path, default=root / "PC1X-153/firmware.bin")
    add_layout_options(parser, root)
    args = parser.parse_args()
    try:
        provenance = None if args.factory_only else args.provenance.read_bytes()
        decoder = LfoDecoder(args.image.read_bytes(), provenance)
        result = decoder.decode(args.program, args.layer, include_fun=args.fun)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
