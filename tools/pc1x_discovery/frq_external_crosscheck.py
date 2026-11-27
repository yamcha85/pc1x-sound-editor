"""Compare pinned external FRQ definitions with retained PC2 evidence, offline."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from . import depth_followup

NAMES_BLOB = "dd3eceb8908f88224c0490e0f500c9a8cde14ca3"
FPARAM_BLOB = "dc32516d7d9149960e77e7700f58c371d271d084"
LEDGER_SHA256 = "e9b246faf69668b987731435dd3cbba0167a1542e9a01d443480a8dfdc5bc151"
# Historical PC2 editor observations, fixed independently of the external source.
COARSE = ((0xe8, "C2"), (0xf4, "C3"), (0, "C4"), (12, "C5"), (0xf5, "C#3"))


def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def function(text, start, next_function):
    if text.count(start) != 1 or text.count(next_function) != 1:
        raise ValueError("external function boundary is ambiguous")
    section = text.split(start, 1)[1].split(next_function, 1)[0]
    if not section:
        raise ValueError("external function not found")
    return section


def definitions(names, fparam):
    frq = function(fparam, "void getFParamFRQ(fparam& fp)", "void getFParamPCH(fparam& fp)")
    for snippet in ("getFreq83(fp._inputCourse)", "getVelTrack96(fp._inputDepth)",
                    "getVelTrack96(fp._inputMaxDepth)"):
        if snippet not in frq:
            raise ValueError("external FRQ dispatch differs from pinned context")
    tablefn = function(names, "int getVelTrack96(int ival)", "float getVelTrack97(int ival)")
    match = re.search(r"const int valtab\[ktabsize\]\s*=\s*\{([^}]*)\}", tablefn, re.S)
    if not match or "nval + 127" not in tablefn or "OrkAssert(ival >= 0)" not in tablefn:
        raise ValueError("external depth table or index rule missing")
    tokens = match.group(1).split(",")
    if any(not re.fullmatch(r"\s*-?\d+\s*", x) for x in tokens if x.strip()):
        raise ValueError("unexpected table token")
    table = [int(x) for x in tokens if x.strip()]
    if len(table) != 255:
        raise ValueError("unexpected external table length")
    freq = function(names, "std::string getFreq83(int ival)", "std::string getLfoShape87(int ival)")
    bias = re.search(r"ival\s*=\s*nval\s*\+\s*(\d+)\s*;", freq)
    mask = re.search(r"ival\s*=\s*ival\s*&\s*(0x[0-9a-fA-F]+)\s*;", freq)
    notes = re.search(r"const char\* nottab\[12\]\s*=\s*\{([^}]*)\}", freq)
    if not bias or not mask or not notes or "makeSigned(ival)" not in freq:
        raise ValueError("external coarse conversion incomplete")
    labels = [x.strip() for x in re.findall(r'"([^"]*)"', notes.group(1))]
    if len(labels) != 12:
        raise ValueError("unexpected external note names")
    signed = function(names, "int makeSigned(int inp)", "const std::map<int, std::string>& get_dspblkmap()")
    if not re.search(r"rval\s*&\s*0x80", signed) or not re.search(r"inp\s*-\s*256", signed):
        raise ValueError("external signed conversion is unrecognized")
    return table, int(bias.group(1)), int(mask.group(1), 16), labels


def depth(table, signed_code):
    index = signed_code + 127
    if index < 0:
        return None  # source asserts for -128; do not wrap or extrapolate
    return table[min(index, len(table) - 1)]


def coarse(raw, bias, mask, names):
    signed = raw - 256 if raw & 0x80 else raw
    index = (signed + bias) & mask
    return f"{names[index % 12]}{index // 12}"


def run(names_path, fparam_path, ledger_path):
    name_bytes, fparam_bytes, ledger_bytes = (Path(p).read_bytes() for p in (names_path, fparam_path, ledger_path))
    if (blob_id(name_bytes), blob_id(fparam_bytes), hashlib.sha256(ledger_bytes).hexdigest()) != (
            NAMES_BLOB, FPARAM_BLOB, LEDGER_SHA256):
        raise ValueError("source or ledger hash mismatch")
    table, bias, mask, labels = definitions(name_bytes.decode("utf-8"), fparam_bytes.decode("utf-8"))
    # Fix conversion definitions before reading, validating, or comparing observed labels.
    ledger = json.loads(ledger_bytes)
    _, detail = depth_followup.verify(ledger, Path(ledger_path).parent)
    counts = defaultdict(Counter)
    shifted = defaultdict(Counter)
    for observation in detail["observations"]:
        field, code, observed = observation["field"], observation["signed_code"], observation["cents"]
        for counter, predicted in ((counts[field], depth(table, code)),
                                   (shifted[field], depth(table, code + 1) if code < 127 else None)):
            counter["unknown" if predicted is None else "match" if predicted == observed else "mismatch"] += 1
    coarse_counts = Counter("match" if coarse(code, bias, mask, labels) == expected else "mismatch"
                            for code, expected in COARSE)
    shifted_coarse = Counter("match" if coarse((code + 1) & 255, bias, mask, labels) == expected else "mismatch"
                             for code, expected in COARSE)
    return {"source_git_blobs_verified": True, "ledger_sha256_verified": True,
            "depth": {field: dict(counter) for field, counter in sorted(counts.items())},
            "depth_shift_plus_one": {field: dict(counter) for field, counter in sorted(shifted.items())},
            "coarse": dict(coarse_counts), "coarse_shift_plus_one": dict(shifted_coarse),
            "source_table_entries": len(table), "pc1x_semantics": "UNKNOWN", "writable_fields": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", type=Path)
    parser.add_argument("fparam", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.names, args.fparam, args.ledger), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
