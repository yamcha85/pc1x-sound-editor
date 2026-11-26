"""Check the Flash/SRAM boundary and Program dispatch in the pinned OS 2.02 image."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import re

from capstone import m68k as m

from . import cpu32_loader_model as loader_model
from . import cpu32_memory as mem
from . import cpu32_parameter_audit as audit
from . import cpu32_tag_frontier as tag_table
from . import cpu32_trace as cpu
from . import pc1x_provenance_paths as paths
from . import preset_alignment as alignment

SIZES = tuple(kib * 1024 for kib in (2, 8, 16, 64, 128, 256, 512, 1024))
SIMCR, CSPAR0, CSPAR1, CSBARBT = 0xfffa00, 0xfffa44, 0xfffa46, 0xfffa48
A0, A3, A5, D0 = m.M68K_REG_A0, m.M68K_REG_A3, m.M68K_REG_A5, m.M68K_REG_D0
DSP_TAGS = (0x50, 0x51, 0x52)
# PC1X-064 manifest at the pinned result commit. The digest identifies the
# entire private evidence artifact, including the actual record list.
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
FACTORY_COUNTS = (1760, 521)


@dataclass(frozen=True)
class Window:
    start: int
    end: int
    readable: bool
    writable: bool

    def contains(self, start, end):
        return self.start <= start < end <= self.end


def covers(windows, start, end):
    """Cover a nonempty interval using adjacent readable chip-select windows."""
    if start >= end:
        return False
    for window in sorted(windows, key=lambda row: row.start):
        if window.readable and window.start <= start < window.end:
            start = window.end
            if start >= end:
                return True
    return False


def decode_window(bar, option, pin):
    # MC68331TS/D Rev. 2, §§3.5.2–3.5.4. These board nets use 16-bit selects.
    width = SIZES[bar & 7]
    base = ((bar & 0xfff8) << 8) & -width
    if pin != 3 or ((option >> 13) & 3) != 3 or ((option >> 4) & 3) != 3:
        raise ValueError("expected a 16-bit select for both lanes and ordinary CPU spaces")
    access = (option >> 11) & 3
    return Window(base, base + width, bool(access & 1), bool(access & 2))


def _imm_word(insn):
    if insn is None or insn.mnemonic != "move.w" or insn.operands[0].type != m.M68K_OP_IMM:
        return None
    address = cpu.absolute_operand(insn, insn.operands[1])
    if address is None:
        return None
    if insn.operands[1].address_mode == m.M68K_AM_ABSOLUTE_DATA_SHORT:
        address = mem.signed(address, 16)
    return address & 0xffffff, insn.operands[0].imm & 0xffff


def configurations(image):
    """Find immediate SIM initialization sequences and decode their hardware selects."""
    results = {}
    for match in re.finditer(rb"\x31\xfc..\xfa\x00", image.data, flags=re.DOTALL):
        entry = image.base + match.start()
        if entry & 1:
            continue
        regs = {}
        cursor = entry
        for _ in range(30):
            insn = image.decode(cursor)
            if insn is None or cpu.operation(insn) not in {"move", "nop"}:
                break
            if pair := _imm_word(insn):
                regs.update((pair,))
            cursor += insn.size
        if regs.get(SIMCR, 0) & 0x40 == 0 or CSPAR0 not in regs or CSPAR1 not in regs:
            continue
        windows = {}
        for select in (-1, 0, 1, 2, 3, 8):
            bar = CSBARBT + 4 * (select + 1)
            par, index = (CSPAR0, select + 1) if select <= 5 else (CSPAR1, select - 6)
            if bar in regs and bar + 2 in regs:
                windows[select] = decode_window(regs[bar], regs[bar + 2], (regs[par] >> (2 * index)) & 3)
        if len(windows) == 6:
            results[entry] = windows
    return results


def locate_startup(image, installer, profiles):
    first = int.from_bytes(image.read(image.base, 4), "big")
    entry = first
    for _ in range(4):
        routine = cpu.walk(image, entry)
        if installer in routine.transfers.values():
            break
        if len(routine.nodes) != 1 or entry not in routine.transfers or cpu.operation(routine.nodes[entry]) != "jmp":
            raise ValueError("image entry does not lead to the PC1X-064 handler installer")
        entry = routine.transfers[entry]
    else:
        raise ValueError("entry jump budget exhausted")
    selected = profiles.keys() & routine.nodes.keys()
    if len(selected) != 1:
        raise ValueError("startup chip selects are ambiguous")
    chosen, = selected
    loops = tag_table.boot_vectors(image, routine.nodes)
    prep = sorted((i for i in routine.nodes.values() if loops[0]["site"] - 32 < i.address < loops[0]["site"]),
                  key=lambda i: i.address)
    if len(prep) < 4:
        raise ValueError("missing bounded vector-table origin")
    load, *stores = prep[-4:]
    if (load.mnemonic != "lea.l" or not paths._register(load.operands[1], A0)
            or any(i.mnemonic != "move.l" or i.operands[0].type != m.M68K_OP_IMM
                   or i.operands[1].address_mode != mem.POST_INC or i.operands[1].reg != A0 for i in stores)):
        raise ValueError("missing bounded vector-table origin")
    vector_base = cpu.absolute_operand(load, load.operands[0])
    if vector_base is None or not all(paths._forward(a, b) for a, b in zip(prep[-4:], stores + [routine.nodes[loops[0]["site"]]])):
        raise ValueError("vector-table origin is discontinuous")
    vbr = [i for i in routine.nodes.values() if i.mnemonic == "movec" and i.operands[1].reg == m.M68K_REG_VBR]
    incoming = mem.incoming_edges(routine)
    before = incoming.get(vbr[0].address, ()) if len(vbr) == 1 else ()
    initializer = routine.nodes[next(iter(before))] if len(before) == 1 else None
    if (len(vbr) != 1 or initializer is None or initializer.mnemonic != "move.l"
            or not paths._forward(initializer, vbr[0]) or not paths._forward(vbr[0], load)
            or initializer.operands[0].type != m.M68K_OP_IMM or initializer.operands[0].imm != vector_base
            or initializer.operands[1].reg != vbr[0].operands[0].reg):
        raise ValueError("independent VBR immediate does not match the vector-table stores")
    a5 = vector_base + 4 * (len(stores) + sum(loop["pointer_count"] for loop in loops))
    return dict(entry=first, startup=entry, configuration=chosen, installer=installer, vector_base=vector_base, a5=a5)


def dispatch_references(image, entry):
    routine = cpu.walk(image, entry)
    references = []
    for site in sorted(routine.unresolved):
        jump = routine.nodes[site]
        if cpu.operation(jump) not in {"jsr", "jmp"} or jump.operands[0].address_mode != mem.REG_INDIRECT or jump.operands[0].reg != A0:
            raise ValueError("unexpected indirect transfer")
        definitions = paths._last_definitions(routine, site, A0)
        if len(definitions) != 1 or definitions[0][1] not in routine.nodes:
            raise ValueError("ambiguous handler-slot definition")
        load = routine.nodes[definitions[0][1]]
        slot = load.operands[0]
        if slot.address_mode == mem.REG_DISP and slot.mem.base_reg == A5:
            references.append((site, slot.mem.disp, False))
        elif (slot.address_mode in loader_model.INDEXED and slot.mem.base_reg == A5 and slot.mem.index_reg == D0
              and slot.mem.scale == 4 and slot.mem.index_size == 0 and not slot.mem.out_disp):
            history = list(mem.linear_history(routine, load.address, mem.incoming_edges(routine), limit=3))
            if [i.mnemonic for i in history] != ["clr.w", "move.b", "ble.b"]:
                raise ValueError("missing signed tag guard")
            clear, read, guard = history
            if (not paths._register(clear.operands[0], D0) or not paths._register(read.operands[1], D0)
                    or read.operands[0].address_mode != mem.POST_INC or read.operands[0].reg != A3):
                raise ValueError("tag guard does not bound the index sourced from the Program cursor")
            target = cpu.branch_target(guard)
            fallthrough = guard.address + guard.size
            if (target not in routine.nodes or fallthrough != load.address
                    or set(routine.successors.get(guard.address, ())) != {target, fallthrough}
                    or reaches_without_recheck(routine, target, load.address, read.address)):
                raise ValueError("rejected tag branch can enter the indexed load without rechecking")
            references.append((site, mem.signed(slot.mem.in_disp or slot.mem.disp, 32), True))
        else:
            raise ValueError("unknown storage backing for the indirect handler")
    return references


def reaches_without_recheck(routine, start, target, recheck):
    """Reject a path whose destination could bypass the next tag read."""
    pending = [start]
    seen = {recheck}
    while pending:
        site = pending.pop()
        if site in seen:
            continue
        if site == target or site not in routine.nodes or site in routine.unresolved or site in routine.transfers:
            return True
        seen.add(site)
        pending.extend(routine.successors.get(site, ()))
    return False


def cursor_advance(image, entry):
    nodes = list(cpu.walk(image, entry).nodes.values())
    if [i.mnemonic for i in nodes] != ["lea.l", "rts"]:
        return None
    source, target = nodes[0].operands
    if source.address_mode == mem.REG_DISP and source.mem.base_reg == A3 and paths._register(target, A3):
        return source.mem.disp
    return None


def verify_provenance(raw):
    if hashlib.sha256(raw).hexdigest() != PROVENANCE_SHA256:
        raise ValueError("provenance artifact differs from the pinned PC1X-064 evidence")
    return json.loads(raw)


def factory_spans(image, records):
    counts = len(records), sum(row["family"] == 138 for row in records)
    if counts != FACTORY_COUNTS:
        raise ValueError("unexpected PC1X-064 factory object population")
    spans = []
    after = image.base
    for row in records:
        start, size = row["address"], row["size"]
        if (type(start) is not int or type(size) is not int or start % 2 or size % 2
                or not after <= start or not 6 <= size <= image.end - start):
            raise ValueError("factory records are unordered, overlapping or outside ROM")
        after = start + size
        spans.append((start, after))
    return spans


def absolute_references(instructions, window):
    """Classify recognized absolute operand uses and retain unknowns separately."""
    references = set()
    for insn in instructions:
        operation = cpu.operation(insn)
        for index, operand in enumerate(insn.operands):
            if operand.address_mode not in cpu.ABSOLUTE:
                continue
            address = cpu.absolute_operand(insn, operand)
            if operand.address_mode == m.M68K_AM_ABSOLUTE_DATA_SHORT:
                address = mem.signed(address, 16)
            address &= 0xffffff
            width = mem.size(insn) if operation in {"move", "movea", "cmp", "cmpa", "cmpi", "tst"} else 0
            kind = "unclassified"
            if operation in {"lea", "pea"}:
                kind = "address"
            elif width and operation == "move" and index == 1:
                kind = "write"
            elif width and operation in {"move", "movea", "cmp", "cmpa", "cmpi", "tst"}:
                kind = "read"
            if window.contains(address, address + max(width, 1)):
                references.add((insn.address, kind, address))
    return sorted(references)


def investigate(archive, provenance_bytes):
    provenance = verify_provenance(provenance_bytes)
    blocks = [alignment.aligned_block(frame, i * alignment.BLOCK_SIZE)
              for i, frame in enumerate(alignment.data_blocks(archive), 1)]
    image = cpu.Image(b"".join(block[4:-4] for block in blocks), int.from_bytes(blocks[0][:4], "big"))
    if (provenance.get("visibility") != "local_only" or provenance["summary"]["os_version"] != "2.02"
            or provenance["summary"]["source_sha256"]["decoded_image"] != alignment.sha(image.data)):
        raise ValueError("input provenance and decoded OS 2.02 image disagree")
    previous = provenance["details"]
    native = previous["native_loader"]
    profiles = configurations(image)
    startup = locate_startup(image, previous["boot_installations"][0][0], profiles)
    selects = profiles[startup["configuration"]]
    flash = [selects[-1], selects[0]]
    alternate = [selects[1], selects[2]]
    sram = selects[3]
    records = native["factory_objects"]
    rom_witnesses = factory_spans(image, records)
    a5 = startup["a5"]
    refs = dispatch_references(image, native["native_header_guard"]["site"])
    table_offset, = {offset for _, offset, indexed in refs if indexed}
    slots = [a5 + offset for _, offset, indexed in refs if not indexed]
    table_start = a5 + table_offset
    table_end = table_start + 4 * len(previous["boot_tag_pointers"])
    if (not sram.readable or not sram.writable or not sram.contains(startup["vector_base"], a5)
            or not sram.contains(table_start, table_end) or any(not table_start <= slot < table_end for slot in slots)):
        raise ValueError("derived table or vector outside the SRAM select")
    if not all(covers(flash, left, right) for left, right in rom_witnesses):
        raise ValueError("original objects conflict with the Flash chip-select mapping")
    cursor_only = {int(tag): address for tag, address in native["cursor_only_handlers"].items()}
    if set(cursor_only) != set(DSP_TAGS) or not all(covers(flash, a, a + 6) and cursor_advance(image, a) == 15
                                                 for a in cursor_only.values()):
        raise ValueError("DSP handlers do not match the established Flash region")
    root_store = image.decode(previous["directory_initializer"]["store"])
    if root_store is None or root_store.mnemonic != "move.l":
        raise ValueError("directory root store does not decode")
    root_slot = root_store.operands[1]
    if root_slot.address_mode != mem.REG_DISP or root_slot.mem.base_reg != A5:
        raise ValueError("directory root is not written relative to A5")
    root_cell = a5 + root_slot.mem.disp
    if not sram.contains(root_cell, root_cell + 4):
        raise ValueError("directory root cell is outside SRAM")

    # Sheet 2, U9A: CA15 is A, CA16 is B, Y2 selects LISA and Y3 is open.
    asic = selects[8]
    if not asic.readable or not asic.writable or asic.end - asic.start != 4 * (1 << 15):
        raise ValueError("chip-select window does not fit the documented ASIC subdecoder")
    lisa = Window(asic.start + (2 << 15), asic.start + (3 << 15), True, True)
    code = cpu.Image(image.data, image.base, ((rom_witnesses[0][0], rom_witnesses[-1][1]),))
    _, routines, starts, _, _, _ = audit.recover(code)
    install = routines[startup["installer"]]
    if native["selector"]["selector"] not in install.transfers.values():
        raise ValueError("startup does not reach the Program ROM selector")
    interface = absolute_references(starts.values(), lisa)
    access_sites = {site for site, kind, _ in interface if kind in {"read", "write"}}
    site_counts = Counter(kind for _, kind in {(site, kind) for site, kind, _ in interface})
    shift = alternate[0].start - flash[0].start
    ram_width = sram.end - sram.start
    swapped_ram = Window(sram.start + ram_width, sram.end + ram_width, True, True)
    summary = dict(os_version="2.02", visibility="aggregate", decoded_image_sha256=alignment.sha(image.data),
                   chip_select_sequences=len(profiles), rooted_application_sequences=1,
                   flash_windows=len(flash), sram_windows=1, asic_windows=1,
                   factory_objects_in_flash=len(rom_witnesses), program_objects_in_flash=sum(r["family"] == 138 for r in records),
                   alternate_position_excludes_original_objects=sum(not covers(alternate, lo, hi) for lo, hi in rom_witnesses),
                   shifted_objects_outside_normal_flash=sum(not covers(flash, lo + shift, hi + shift) for lo, hi in rom_witnesses),
                   shifted_sram_excludes_vector_and_table=not swapped_ram.contains(startup["vector_base"], a5)
                   and not swapped_ram.contains(table_start, table_end),
                   directory_root_cell_in_sram=True, startup_reaches_rom_selector=True,
                   lisa_absolute_address_references=site_counts["address"], lisa_absolute_memory_access_sites=len(access_sites),
                   lisa_absolute_read_sites=site_counts["read"], lisa_absolute_write_sites=site_counts["write"],
                   lisa_unclassified_reference_sites=site_counts["unclassified"],
                   fixed_dispatch_sites=len(slots), distinct_fixed_slots=len(set(slots)),
                   indexed_dispatch_sites=sum(indexed for _, _, indexed in refs),
                   cursor_only_dsp_handlers=len(cursor_only), verified_filter_coarse_reads=0)
    local = dict(summary=summary, startup=startup, rooted_windows={k: asdict(v) for k, v in selects.items()},
                 slot_table=[table_start, table_end], directory_root_cell=root_cell, lisa_references=sorted(interface),
                 dispatch_sites=refs, fixed_slot_frequency=dict(Counter(slots)),
                 dsp_slots=[(tag, table_start + 4 * tag, cursor_only[tag]) for tag in DSP_TAGS])
    return summary, local


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("provenance", type=Path, help="PC1X-064 local evidence")
    parser.add_argument("--local-output", type=Path, help="new private JSON path outside Git")
    inputs = parser.parse_args()
    summary, local = investigate(inputs.archive, inputs.provenance.read_bytes())
    if inputs.local_output:
        with inputs.local_output.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(local, output, indent=2)
            output.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
