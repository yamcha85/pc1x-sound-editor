"""Bounded indirect table provenance in previously reconstructed CPU32 graphs."""
import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_memory as memory
from . import cpu32_layer_replay as machine
from . import cpu32_trace as cpu
from .frq_external_crosscheck import NAMES_BLOB, FPARAM_BLOB, blob_id, definitions
from .frq_firmware_anchor import PC1_SHA, PC2_SHA, representations
from .frq_reference_audit import PRIOR_SHA, CALIBRATION_SHA, digest
from .local_output import write_json

OFFSETS_SHA = "85ca0651190f8aca2eca036d4542db745067267556d206c8c7e5bd08e4da159f"
INDEXED = (m.M68K_AM_AREGI_INDEX_8_BIT_DISP, m.M68K_AM_AREGI_INDEX_BASE_DISP)
SAFE_OPS = {"move", "movea", "moveq", "lea", "adda", "suba", "addq", "subq", "nop",
            "cmp", "cmpa", "cmpi", "tst", "btst"}
NONWRITING = {"cmp", "cmpa", "cmpi", "tst", "btst", "lea"}


def assess_read(base, index, scale, displacement, width, lo, hi, *, origin=True, clobber=False, merge=False):
    """A resolved numeric read is structural only; no runtime/DSP claim is implied."""
    if not origin or clobber or merge or base is None or index is None:
        return "unknown"
    if width != 2 or scale not in (1, 2, 4, 8):
        return "unknown"
    address = base + index * scale + displacement
    return "resolved" if lo <= address and address + width <= hi and address % 2 == 0 else "outside"


def safe_origins(image, history, known_data):
    regs = {}
    for insn in history:
        op = cpu.operation(insn)
        operands = insn.operands
        if (op not in SAFE_OPS or (operands and operands[-1].type == m.M68K_OP_MEM and op not in NONWRITING)):
            regs.clear()
            continue
        memory.register_effect(image, insn, regs)
        for reg, origin in list(regs.items()):
            if origin.slot is not None and not any(a <= origin.slot and origin.slot + 4 <= b for a, b in known_data):
                regs.pop(reg)
    return regs


def graph(image, metadata, calibration, model):
    if model == "pc1_os202":
        excluded = tuple(metadata["excluded_factory_range"])
        image = cpu.Image(image.data, image.base, (excluded,))
        switches = {row["address"]: cpu.Dispatch(**dict(row, targets=tuple(row["targets"])))
                    for row in metadata["dispatches"]}
        routines, starts = cpu.recover(image, metadata["framed_entries"], switches)
        known_data = [excluded]
    else:
        roots = cpu.framed_entries(image)
        if int(calibration["pc2"][0], 16) not in roots:
            raise ValueError("PC2 calibration root missing")
        routines, starts = cpu.recover(image, roots)
        anchor = image.data.index(b"Stereo Grand\0") - 6
        cursor = anchor
        for number in range(1, 129):
            record = image.data[cursor:cursor + 4]
            if len(record) != 4 or int.from_bytes(record[:2], "big") != 0xa800 + number:
                raise ValueError("PC2 factory chain mismatch")
            size = int.from_bytes(record[2:], "big")
            if size < 8 or cursor + size > len(image.data):
                raise ValueError("invalid PC2 record bounds")
            cursor += size
        if image.data[cursor] != 0xaa:
            raise ValueError("PC2 following family mismatch")
        known_data = [(image.base + anchor, image.base + cursor)]
    return image, routines, starts, known_data


class ReadOnlyWindow(machine.Replay):
    """Model only reads with a bounded, previously identified origin."""

    def __init__(self, image, known_data):
        super().__init__(image, ())
        self.known_data = known_data

    def _memory_bits(self, address, width):
        if not any(lo <= address and address + width <= hi for lo, hi in self.known_data):
            raise machine.ReplayStop("unverified memory origin", self.site, address)
        return super()._memory_bits(address, width)


def decode_read_window(image, history, instruction, source, known_data):
    state = ReadOnlyWindow(image, known_data)
    for item in history:
        try:
            if state.step(item) != item.address + item.size:
                state = ReadOnlyWindow(image, known_data)
        except machine.ReplayStop:
            state = ReadOnlyWindow(image, known_data)
    try:
        address = state.address(instruction, source, 2)
    except machine.ReplayStop:
        return None
    return address, tuple(state.accesses)


def probe_model(image, routines, starts, known_data, lo, hi, *, retry=False):
    raw = {}
    for offset in range(0, len(image.data) - 3, 2):
        value = int.from_bytes(image.data[offset:offset + 4], "big")
        if lo <= value < hi:
            raw[image.base + offset] = value
    data_slots = {slot for slot in raw if any(a <= slot and slot + 4 <= b for a, b in known_data)}
    # A raw value is not a pointer. Count only explicit 32-bit source loads in the graph.
    slot_readers = set()
    data_readers = set()
    for site, insn in starts.items():
        if cpu.operation(insn) not in ("move", "movea") or memory.size(insn) != 4 or len(insn.operands) != 2:
            continue
        source, dest = insn.operands
        if source.type != m.M68K_OP_MEM or dest.type != m.M68K_OP_REG:
            continue
        address = cpu.absolute_operand(insn, source)
        if address in raw:
            slot_readers.add(site)
            if address in data_slots:
                data_readers.add(site)
    # Second pass: bounded unique predecessors of word memory-source reads.
    counts = Counter()
    candidates = {}
    visited = set()
    retry_counts = Counter()
    retry_sites = set()
    for routine in routines.values():
        incoming = memory.incoming_edges(routine)
        for site, insn in routine.nodes.items():
            if cpu.operation(insn) != "move" or memory.size(insn) != 2 or len(insn.operands) != 2:
                continue
            source, destination = insn.operands
            if source.type != m.M68K_OP_MEM or destination.type != m.M68K_OP_REG:
                continue
            previous_modes = (*INDEXED, memory.REG_DISP, memory.REG_INDIRECT)
            if source.address_mode not in previous_modes and not (retry and source.address_mode in machine.PC_INDEXED):
                continue
            visited.add(site)
            history = list(memory.linear_history(routine, site, incoming, limit=16))
            if retry:
                resolved = decode_read_window(image, history, insn, source, known_data)
                if resolved is None:
                    continue
                address, accesses = resolved
                if site not in retry_sites:
                    retry_sites.add(site)
                    retry_counts["resolved_addresses"] += 1
                    retry_counts["with_prior_data_read"] += bool(accesses)
                    retry_counts["pc_relative_indexed"] += source.address_mode in machine.PC_INDEXED
                if lo <= address and address + 2 <= hi and address % 2 == 0:
                    candidates.setdefault(site, {"site": site, "routine": routine.entry,
                                                 "address": address, "width": 2,
                                                 "result": "resolved",
                                                 "prior_reads": [entry.detail() for entry in accesses]})
                continue
            regs = safe_origins(image, history, known_data)
            if source.address_mode in INDEXED:
                info = source.mem
                if info.out_disp:
                    continue  # unsupported memory-indirect displacement
                base_origin = regs.get(info.base_reg)
                index_origin = regs.get(info.index_reg) if info.index_reg != m.M68K_REG_INVALID else None
                base = base_origin.value if base_origin else None
                index = 0 if info.index_reg == m.M68K_REG_INVALID else (
                    memory.signed(index_origin.value, 32 if info.index_size else 16)
                    if index_origin and index_origin.value is not None else None)
                scale = info.scale or 1
                displacement = memory.signed(info.in_disp if info.in_disp else info.disp, 32)
            elif source.address_mode == memory.REG_DISP:
                origin = regs.get(source.mem.base_reg)
                base, index, scale, displacement = (origin.value if origin else None), 0, 1, source.mem.disp
            else:
                origin = regs.get(source.reg)
                base, index, scale, displacement = (origin.value if origin else None), 0, 1, 0
            if base is None or (index is None and not lo <= base + displacement < hi):
                continue
            result = assess_read(base, index, scale, displacement, 2, lo, hi)
            if result != "outside" or lo <= base + displacement < hi:
                counts[result] += 1
            if result in ("resolved", "unknown"):
                candidates.setdefault(site, {"site": site, "routine": routine.entry, "result": result,
                                              "base": base, "index": index, "scale": scale,
                                              "displacement": displacement, "width": 2})
    limited = sorted(candidates.values(), key=lambda x: x["site"])[:2]
    return {"raw_aligned_candidates": len(raw), "candidate_slots_in_known_data": len(data_slots),
            "decoded_absolute_slot_readers": len(slot_readers), "decoded_known_data_slot_readers": len(data_readers),
            "unique_word_read_sites_screened": len(visited),
            "resolved_word_reads": sum(x["result"] == "resolved" for x in candidates.values()),
            "unresolved_index_sites": sum(x["result"] == "unknown" for x in candidates.values()),
            "discarded_out_of_range": counts["outside"], "candidate_budget_exceeded": len(candidates) > 2,
            **({"retry_address_resolution": {key: retry_counts[key] for key in
                 ("resolved_addresses", "with_prior_data_read", "pc_relative_indexed")}} if retry else {}),
            "classes": {"a": "bounded absolute pointer-slot load", "b": "bounded constructed base/index",
                        "c": "bounded materialized segment-base displacement"}}, limited


def run(names, fparam, pc1, pc2, evidence, calibration, offsets, *, retry=False):
    values = [Path(p).read_bytes() for p in (names, fparam, pc1, pc2, evidence, calibration, offsets)]
    if (blob_id(values[0]), blob_id(values[1]), digest(values[2]), digest(values[3]), digest(values[4]),
            digest(values[5]), digest(values[6])) != (NAMES_BLOB, FPARAM_BLOB, PC1_SHA, PC2_SHA,
                                                       PRIOR_SHA, CALIBRATION_SHA, OFFSETS_SHA):
        raise ValueError("source, image, graph or preflight offset hash mismatch")
    table, _, _, _ = definitions(values[0].decode(), values[1].decode())
    signature = representations(table)["be16_full"][0]
    metadata, calibration, offsets = (json.loads(values[i]) for i in (4, 5, 6))
    if metadata["transport_base"] != 65536 or metadata["summary"]["source_sha256"]["decoded_image"] != PC1_SHA:
        raise ValueError("PC1 saved graph mapping mismatch")
    summary, details = {}, {}
    for label, raw_image in (("pc1_os202", values[2]), ("pc2_os400", values[3])):
        row = offsets[label]
        full = row["be16_full"]["matches"]
        if (len(full) != 1 or row["be16_nonnegative"]["matches"] != [full[0] + 254]
                or row["be32_full"]["matches"] or row["be32_nonnegative"]["matches"]
                or raw_image[full[0]:full[0] + len(signature)] != signature):
            raise ValueError("unique table or image offset mismatch")
        image, routines, starts, known_data = graph(cpu.Image(raw_image, 65536), metadata, calibration, label)
        lo, hi = image.base + full[0], image.base + full[0] + len(signature)
        summary[label], details[label] = probe_model(image, routines, starts, known_data, lo, hi, retry=retry)
        summary[label].update(graph_instructions=len(starts), data_anchor_verified=True,
                              mapping="PC1 anchored 0x10000" if label == "pc1_os202" else "PC2 candidate 0x10000",
                              specific_dsp_origin="UNKNOWN", destination="UNKNOWN")
    summary["pc1x_os101"] = "UNKNOWN: executable not available"
    return summary, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("names", "fparam", "pc1", "pc2", "evidence", "calibration", "offsets"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", required=True, type=Path)
    parser.add_argument("--retry", action="store_true", help="Resolve read-only CPU32 instruction windows")
    args = parser.parse_args()
    inputs = (args.names, args.fparam, args.pc1, args.pc2, args.evidence, args.calibration, args.offsets)
    try:
        summary, details = run(*inputs, retry=args.retry)
        write_json(args.local_output, details, private=True, inputs=inputs)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
