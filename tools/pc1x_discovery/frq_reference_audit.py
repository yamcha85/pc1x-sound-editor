"""Bounded references to the unique FRQ table in previously anchored graphs."""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_trace as cpu
from . import cpu32_memory as memory
from .frq_external_crosscheck import NAMES_BLOB, FPARAM_BLOB, blob_id, definitions
from .frq_firmware_anchor import PC1_SHA, PC2_SHA, representations
from .local_output import write_json

PRIOR_SHA = "4abf0ac9847ff24c879b546ddabd12c40b4fe3e481cb426142a187fc8d0c8ad9"
CALIBRATION_SHA = "2ed0cae4c149649e25cd9a07dda02a7aa170733de9f6e0f59a427e6126fe2028"


def digest(value):
    return hashlib.sha256(value).hexdigest()


def refs(image, starts, lo, hi):
    raw = []
    for offset in range(0, len(image.data) - 3, 2):
        value = int.from_bytes(image.data[offset:offset + 4], "big")
        if lo <= value < hi:
            raw.append(image.base + offset)
    found = []
    for site, insn in starts.items():
        for operand in insn.operands:
            address = cpu.absolute_operand(insn, operand)
            mode = "direct"
            if operand.address_mode == m.M68K_AM_PCI_INDEX_8_BIT_DISP:
                address = insn.address + 2 + operand.mem.disp
                mode = "pc_index_base"
            if address is None and operand.type == m.M68K_OP_IMM and memory.size(insn) == 4:
                address = operand.imm & 0xffffffff
                mode = "immediate_constant"
            if address is not None and lo <= address < hi:
                found.append({"site": site, "target": address, "mode": mode,
                              "operation": insn.mnemonic, "operand_width_bytes": memory.size(insn)})
    return {"raw_aligned_words": len(raw), "decoded_reference_operands": len(found),
            "direct_address_operands": sum(r["mode"] == "direct" for r in found),
            "pc_index_base_operands": sum(r["mode"] == "pc_index_base" for r in found),
            "immediate_constant_operands": sum(r["mode"] == "immediate_constant" for r in found)}, found


def run(names, fparam, pc1, pc2, evidence, calibration, offsets):
    raw = [Path(p).read_bytes() for p in (names, fparam, pc1, pc2, evidence, calibration)]
    if (blob_id(raw[0]), blob_id(raw[1]), digest(raw[2]), digest(raw[3]), digest(raw[4]), digest(raw[5])) != (
            NAMES_BLOB, FPARAM_BLOB, PC1_SHA, PC2_SHA, PRIOR_SHA, CALIBRATION_SHA):
        raise ValueError("pinned input hash mismatch")
    table, _, _, _ = definitions(raw[0].decode(), raw[1].decode())
    signature = representations(table)["be16_full"][0]
    matches = json.loads(Path(offsets).read_text(encoding="utf-8"))
    metadata = json.loads(raw[4])
    if metadata["summary"]["source_sha256"]["decoded_image"] != PC1_SHA:
        raise ValueError("prior graph image mismatch")
    calibration = json.loads(raw[5])
    results, details = {}, {}
    for label, payload in (("pc1_os202", raw[2]), ("pc2_os400", raw[3])):
        full = matches[label]["be16_full"]["matches"]
        half = matches[label]["be16_nonnegative"]["matches"]
        if (len(full) != 1 or half != [full[0] + 254]
                or matches[label]["be32_full"]["matches"] or matches[label]["be32_nonnegative"]["matches"]
                or payload[full[0]:full[0] + len(signature)] != signature):
            raise ValueError("candidate is not the unique precomputed full/half match")
        lo, hi = 65536 + full[0], 65536 + full[0] + len(signature)
        if label == "pc1_os202":
            excluded = tuple(metadata["excluded_factory_range"])
            image = cpu.Image(payload, 65536, (excluded,))
            switches = {row["address"]: cpu.Dispatch(**dict(row, targets=tuple(row["targets"])))
                        for row in metadata["dispatches"]}
            roots = metadata["framed_entries"]
            routines, starts = cpu.recover(image, roots, switches)
            spans = metadata["code_spans"]
            overlap = any(lo < end and start < hi for start, end in spans)
            factory_overlap = lo < excluded[1] and excluded[0] < hi
            region = "overlaps prior code" if overlap else "prior factory interval" if factory_overlap else "outside known prior code/factory intervals"
            scope = "PC1X-063 stored framed roots and stored dispatches"
        else:
            image = cpu.Image(payload, 65536)
            # Reconstruct the same framed-root graph used by the PC1X-076 probe.
            roots = cpu.framed_entries(image)
            if int(calibration["pc2"][0], 16) not in roots:
                raise ValueError("PC2 calibrated entry is not in the previous graph")
            routines, starts = cpu.recover(image, roots)
            overlap = any(lo < site + insn.size and site < hi for site, insn in starts.items())
            region = "overlaps previous framed graph" if overlap else "outside previous framed graph; object region UNKNOWN"
            scope = "PC1X-076 reconstructed framed-root graph; candidate map"
        summary, located = refs(image, starts, lo, hi)
        results[label] = {"region": region, "scope": scope, "routine_count": len(routines),
                          "decoded_instruction_count": len(starts), **summary,
                          "consumer": "UNKNOWN", "dsp_depth_origin": "UNKNOWN"}
        details[label] = {"table_start": lo, "table_end": hi, "reference_operands": located}
    results["pc1x_os101"] = "UNKNOWN: no executable image"
    return results, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("names", "fparam", "pc1", "pc2", "evidence", "calibration", "offsets"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", required=True, type=Path)
    args = parser.parse_args()
    inputs = (args.names, args.fparam, args.pc1, args.pc2, args.evidence, args.calibration, args.offsets)
    try:
        summary, details = run(*inputs)
        write_json(args.local_output, details, private=True, inputs=inputs)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
