"""Read the static LFO compiler inputs of a pinned PC1X OS 1.01 Primary layer.

Example: python -m tools.decode_pc1x_lfo_firmware 81 1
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


def _layers(record, sizes):
    start = 4 + int.from_bytes(record[4:6], "big")
    sections, terminator = walk_program_tags(record, start, sizes)
    if terminator is None or len(record) - terminator not in (1, 2):
        raise ValueError("Invalid Primary tag chain")
    layers = []
    for pos, tag in sections:
        if tag == 9:
            layers.append({})
        elif layers and tag in LFO_TAGS:
            if tag in layers[-1] or sizes[tag] != 8:
                raise ValueError("Invalid LFO tag geometry")
            layers[-1][tag] = record[pos:pos+8]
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


class LfoDecoder:
    """C-PC1X-117 through 121. LFO2 values describe the shared branch only."""

    def __init__(self, data, provenance):
        if hashlib.sha256(data).hexdigest() != FACTORY_101_SHA256:
            raise ValueError("Expected PC1X-153 OS 1.01 image")
        loader = verify_provenance(provenance)["details"]["native_loader"]
        sizes = {int(tag): width for tag, width in loader["initialized_tag_sizes"].items()}
        self.programs = [_layers(record, sizes) for record in primary_records(data).values()]
        _, records = scan_region(Image(data, 0), 524710, len(data)-524710, header_size=0)
        self.shapes = {
            r.ident: data[r.address+6:r.address+r.size].split(b"\0", 1)[0].decode("ascii")
            for r in records if r.family == 114
        }
        if len(self.shapes) != 45:
            raise ValueError("Unexpected LFO shape directory")
        self.rates = tuple(
            int.from_bytes(data[i:i+2], "big", signed=True)
            for i in range(97468, 97468+2*187, 2)
        )

    def decode(self, program, layer):
        if type(program) is not int or not 1 <= program <= len(self.programs):
            raise ValueError("Expected a Primary Program number from 1 to 128")
        layers = self.programs[program-1]
        if type(layer) is not int or not 1 <= layer <= len(layers):
            raise ValueError("Layer unavailable in the selected Program")
        tags = layers[layer-1]
        return {
            "os": "1.01", "program": program, "layer": layer,
            "source": "firmware_static", "editing_authorized": False,
            "lfo1": _decode_tag(tags.get(0x14), self.shapes, self.rates),
            "lfo2": _decode_tag(tags.get(0x15), self.shapes, self.rates),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=int)
    parser.add_argument("layer", type=int)
    root = Path.home() / "AppData/Local/Pc1xResearch"
    parser.add_argument("--image", type=Path, default=root / "PC1X-153/firmware.bin")
    parser.add_argument("--provenance", type=Path, default=root / "PC1X-064/object-provenance-final.json")
    args = parser.parse_args()
    try:
        decoder = LfoDecoder(args.image.read_bytes(), args.provenance.read_bytes())
        result = decoder.decode(args.program, args.layer)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
