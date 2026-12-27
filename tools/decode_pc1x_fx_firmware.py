"""Local PC1X OS 1.01 FX panel decoder. See C-PC1X-110 through C-PC1X-115.

Run as python -m tools.decode_pc1x_fx_firmware B 18 0 16
The argument is a logical panel code, not a byte from an unverified dump.
"""
import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.engine import decode_observed_program
from tools.pc1x_discovery.preset_alignment import PIANO_SHA256
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
from tools.verify_program_identity import CONTEXT, verify

SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
BASE = 65536
# File offsets and divisors verified against the indexed routines.
LOOKUPS = {
    2: (100540, 1), 19: (89532, 1), 36: (405204, 10), 45: (405384, 10),
    47: (406662, 100), 58: (407256, 1), 60: (408262, 100),
    61: (408832, 10), 78: (408920, 10), 96: (410686, 100),
}
SCALES = {8: (5, 10), 12: (5, 100), 13: (2, 10), 23: (15, 10),
          42: (1, 100), 72: (20, 1)}
# Jump table, code adjustment and zero fallback.
JUMPS = {62: (250662, 0), 64: (250964, 0), 81: (252110, 2),
         95: (254174, -1), 102: (255220, -1)}
CHOICES = {50: (249348, 249340), 87: (252472, 252480, 252488, 252496),
           101: (255164, 255172)}


@dataclass(frozen=True)
class Parameter:
    name: str
    minimum: int
    maximum: int
    default: int
    formatter: int
    unit: str | None


def _word(data, offset, signed=False):
    return int.from_bytes(data[offset:offset+2], "big", signed=signed)


def _text(data, start, end):
    return data[start:end].split(b"\0", 1)[0].decode("ascii").strip()


def _label(data, instruction):
    offset = int.from_bytes(data[instruction+2:instruction+6], "big") - BASE
    return _text(data, offset, offset+32)


def _fraction(code):
    if code == 254:
        return "32"
    for start, whole, step in ((228, 19, 12), (168, 9, 4), (120, 5, 2), (0, 0, 1)):
        if code >= start:
            integer, remainder = divmod(whole*24 + (code-start)*step, 24)
            if not remainder:
                return str(integer)
            prefix = f"{integer} " if integer else ""
            return f"{prefix}{remainder}/24"


def _display(data, formatter, code):
    if formatter in (0, 1):
        return str(code)
    if formatter in SCALES:
        multiplier, divisor = SCALES[formatter]
        return f"{code*multiplier/divisor:.{len(str(divisor))-1}f}"
    if formatter in LOOKUPS:
        if formatter == 61 and code == 44:
            return "Inf"
        start, divisor = LOOKUPS[formatter]
        value = _word(data, start+2*code, signed=True)
        if formatter == 36 and value == 9999:
            return "Inf"
        return f"{value/divisor:.{len(str(divisor))-1}f}"
    if formatter == 49:
        if code == -128:
            return "Off"
        return f"{code+48 if code <= -96 else code/2:.1f}"
    if formatter == 53:
        return str(code) if code else "System"
    if formatter == 90:
        return _fraction(code)
    if formatter == 43:
        pos = 0x7a12a + 3*(code % 12)
        return _text(data, pos, pos+3) + str(int((code-12)/12))
    if formatter in CHOICES:
        return _label(data, CHOICES[formatter][code])
    if formatter in JUMPS:
        table, shift = JUMPS[formatter]
        index = code + shift
        if index < 0:
            return _label(data, table + (32 if formatter == 95 else 12))
        return _label(data, table + _word(data, table+2*index))
    raise ValueError("Unsupported FX formatter")


def _parameter(data, pos, end):
    key = _word(data, pos+2, signed=True)
    label = pos + 14 + 2*_word(data, pos+12)
    if label >= end:
        raise ValueError("Invalid FX label")
    name = _text(data, label, end)
    low, high, default = data[pos+4:pos+7]
    if low >= 128:
        low -= 256
        high = high-256 if high >= 128 else high
        default = default-256 if default >= 128 else default
    if not low <= default <= high:
        raise ValueError("Invalid FX default")
    formatter = _word(data, pos+10)
    unit = {61: "s", 96: "s", 49: "dB", 53: "BPM"}.get(formatter)
    if name == "HF Damping" and formatter == 2:
        unit = "Hz"
    if name in ("Size Scale", "Density") and formatter == 12:
        unit = "x"
    if name == "Mix Chorus" and formatter == 0:
        unit = "%"
    return key, Parameter(name, low, high, default, formatter, unit)


class FxDecoder:
    """Verified OS 1.01 descriptors only. No Program writes or device I/O."""

    def __init__(self, data):
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Expected PC1X-153 OS 1.01 image")
        self._data = bytes(data)
        image = Image(self._data, 0)
        _, records = scan_region(image, 589856, len(data)-589856, header_size=0)
        self.parameters = {}
        for record in records:
            if record.family not in (151, 152):
                continue
            bank = "A" if record.family == 151 else "B"
            start = record.address + 4 + _word(data, record.address+4)
            pos = start+20
            for _ in range(_word(data, start+18)):
                end = pos+_word(data, pos)
                if end < pos+14 or end > record.address+record.size:
                    raise ValueError("Invalid FX descriptor")
                key, param = _parameter(data, pos, end)
                if key != -1:
                    identifier = (bank, record.ident, key)
                    if identifier in self.parameters:
                        raise ValueError("Duplicate FX parameter")
                    self.parameters[identifier] = param
                pos = end

    def decode(self, bank, effect, key, code):
        if bank not in ("A", "B") or any(type(v) is not int for v in (effect, key, code)):
            raise ValueError("Expected bank A/B and integer effect, key and code")
        parameter = self.parameters.get((bank, effect, key))
        if parameter is None:
            raise ValueError("Unknown FX parameter")
        if not parameter.minimum <= code <= parameter.maximum:
            raise ValueError("Code outside the parameter domain")
        value = _display(self._data, parameter.formatter, code)
        return {
            "os": "1.01", "bank": bank, "effect": effect, "key": key,
            "name": parameter.name, "code": code, "value": value,
            "unit": parameter.unit if value not in ("Off", "System") else None,
            "minimum": parameter.minimum, "maximum": parameter.maximum,
            "default": parameter.default, "ambiguous_display": parameter.formatter == 43,
            "source": "firmware_static", "editing_authorized": False,
        }


def _read_program_fx(decoder, body):
    # C-PC1X-146 and 147. Only the observed layout and routing states are supported.
    if len(body) != 1218 or body[0] != 8 or body[40] != 65:
        raise ValueError("Unsupported expanded Program layout")
    routing = body[55]
    if routing not in (1, 2, 3):
        raise ValueError("Unverified FX routing state")
    banks = {}
    for index, bank in enumerate(("A", "B")):
        pos = 44 + 4 * index
        enabled = bool(routing & (1 << index))
        if body[pos+3] != int(not enabled):
            raise ValueError("Inconsistent FX routing flags")
        effect = _word(body, pos)
        parameters = []
        for key in range(4):
            raw = body[56 + 4 * index + key]
            descriptor = decoder.parameters.get((bank, effect, key))
            if descriptor is None:
                raise ValueError("Unknown FX parameter")
            code = raw - 256 if descriptor.minimum < 0 and raw >= 128 else raw
            parameters.append(decoder.decode(bank, effect, key, code))
        banks[bank] = {"routed": enabled, "effect": effect, "parameters": parameters}
    return {"routing_code": routing, "banks": banks, "editing_authorized": False}


def decode_program_fx(decoder, frame):
    digest = hashlib.sha256(frame).hexdigest()
    if verify(frame, digest, CONTEXT)["status"] != "PASS":
        raise ValueError("Unverified Program frame")
    name, body = decode_observed_program(frame, allow_attested_selector=digest == PIANO_SHA256)
    result = _read_program_fx(decoder, body)
    result.update(program=name, source="observed_program", descriptor_os="1.01")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", choices=("A", "B"), nargs="?")
    parser.add_argument("effect", type=int, nargs="?")
    parser.add_argument("key", type=int, nargs="?")
    parser.add_argument("code", type=int, nargs="?")
    parser.add_argument("--program-file", type=Path, help="inspect a supported local Program frame")
    parser.add_argument("--image", type=Path, default=Path.home() /
                        "AppData/Local/Pc1xResearch/PC1X-153/firmware.bin")
    args = parser.parse_args()
    try:
        decoder = FxDecoder(args.image.read_bytes())
        fields = (args.bank, args.effect, args.key, args.code)
        if args.program_file is not None:
            if any(field is not None for field in fields):
                parser.error("Use --program-file alone or supply bank, effect, key and code")
            result = decode_program_fx(decoder, args.program_file.read_bytes())
        else:
            result = decoder.decode(*fields)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
