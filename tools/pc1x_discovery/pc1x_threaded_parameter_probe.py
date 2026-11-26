"""Check a native Program conversion and its emitted callback on the OS 2.02 corpus."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from capstone import m68k as m

from . import cpu32_memory as mem
from . import cpu32_trace as cpu
from . import pc1x_memory_edges as board
from . import pc1x_provenance_paths as paths
from . import pc1x_runtime_layer as runtime
from . import preset_alignment as alignment
from .local_output import new_output, write_json

A0, A2, A3, A4 = m.M68K_REG_A0, m.M68K_REG_A2, m.M68K_REG_A3, m.M68K_REG_A4
D0, D1 = m.M68K_REG_D0, m.M68K_REG_D1
MEMORY_MAP_SHA256 = "b103449e73fa1ff02a01e113c85d9fde40009eab3b574a0609119390b9b7aa7f"


def walk_prefix(image, start, mnemonics):
    sequence = []
    position = start
    for name in mnemonics.split():
        insn = image.decode(position)
        if insn is None or insn.mnemonic != name:
            raise ValueError("unexpected conversion instruction")
        sequence.append(insn)
        position += insn.size
    return sequence


def post_increment(operand, register):
    return operand.address_mode == mem.POST_INC and operand.reg == register


def describe_conversion(image, entry):
    emit, store_callback, skip, read_a, signed_a, scale, read_b, signed_b, add, store_word = walk_prefix(
        image, entry, "lea.l move.l addq.l move.b ext.w muls.w move.b ext.w add.w move.w")
    reg = paths._register
    if (emit.operands[0].address_mode != m.M68K_AM_PCI_DISP or not reg(emit.operands[1], A0)
            or not reg(store_callback.operands[0], A0) or not post_increment(store_callback.operands[1], A2)
            or skip.operands[0].type != m.M68K_OP_IMM or not reg(skip.operands[1], A3)
            or scale.operands[0].type != m.M68K_OP_IMM or not reg(scale.operands[1], D0)
            or not reg(add.operands[0], D1) or not reg(add.operands[1], D0)
            or not reg(store_word.operands[0], D0) or not post_increment(store_word.operands[1], A2)):
        raise ValueError("payload-to-word register flow does not match")
    for read, extend, register in ((read_a, signed_a, D0), (read_b, signed_b, D1)):
        if not post_increment(read.operands[0], A3) or not reg(read.operands[1], register) or not reg(extend.operands[0], register):
            raise ValueError("payload byte does not reach signed conversion")
    return dict(handler=entry, callback=cpu.absolute_operand(emit, emit.operands[0]),
                word_store=store_word.address, offset_from_tag=1 + skip.operands[0].imm,
                pair_stride=1, multiplier=mem.signed(scale.operands[0].imm, 16), output_offset=4,
                input_reads=(read_a.address, read_b.address))


def describe_callback(image, entry):
    save, emit, store, load, add_base = walk_prefix(image, entry, "move.l lea.l move.l movea.w lea.l")
    reg = paths._register
    if (not reg(save.operands[0], A2) or save.operands[1].address_mode != mem.REG_DISP
            or save.operands[1].mem.base_reg != A4 or not reg(emit.operands[1], A0)
            or not reg(store.operands[0], A0) or not post_increment(store.operands[1], A2)
            or not post_increment(load.operands[0], A3) or not reg(load.operands[1], A0)
            or add_base.operands[0].address_mode != mem.REG_DISP or add_base.operands[0].mem.base_reg != A0
            or not reg(add_base.operands[1], A0)):
        raise ValueError("callback does not read a signed word from the incoming cursor")
    return dict(word_read=load.address, signed_offset=add_base.operands[0].mem.disp)


def layer_calls(image, entry, first_slot):
    """Confirm the layer's guarded fixed-slot calls and its emitted continuation."""
    routine = cpu.walk(image, entry)
    incoming = mem.incoming_edges(routine)
    result = {}
    wanted = {0x40, *board.DSP_TAGS}
    for compare in routine.nodes.values():
        if compare.mnemonic != "cmpi.b" or not post_increment(compare.operands[1], A3):
            continue
        literal = compare.operands[0]
        if literal.type != m.M68K_OP_IMM or literal.imm not in wanted:
            continue
        tag = literal.imm
        branch = routine.nodes[compare.address + compare.size]
        if cpu.operation(branch) not in {"beq", "bne"} or incoming[branch.address] != {compare.address}:
            raise ValueError("layer tag comparison does not guard the handler")
        selected = cpu.branch_target(branch) if cpu.operation(branch) == "beq" else branch.address + branch.size
        load, call = walk_prefix(image, selected, "movea.l jsr")
        source = load.operands[0]
        if (incoming[load.address] != {branch.address} or incoming[call.address] != {load.address}
                or source.address_mode != mem.REG_DISP or source.mem.base_reg != board.A5
                or source.mem.disp != first_slot + 4 * tag or not paths._register(load.operands[1], A0)
                or call.operands[0].address_mode != mem.REG_INDIRECT or call.operands[0].reg != A0 or tag in result):
            raise ValueError("guarded layer branch does not use its matching dispatch slot")
        result[tag] = dict(compare=compare.address, call=call.address)
    if result.keys() != wanted:
        raise ValueError("incomplete layer dispatch")
    reads = list(mem.linear_history(routine, result[0x40]["compare"], incoming, limit=2))
    if [i.mnemonic for i in reads] != ["lea.l", "move.l"]:
        raise ValueError("no continuation preceding the first layer conversion")
    emit, store = reads
    if (emit.operands[0].address_mode != m.M68K_AM_PCI_DISP or not paths._register(emit.operands[1], A0)
            or not paths._register(store.operands[0], A0) or not post_increment(store.operands[1], A2)):
        raise ValueError("layer continuation is not emitted into the conversion buffer")
    continuation = cpu.absolute_operand(emit, emit.operands[0])
    steps = walk_prefix(image, continuation, "movea.l move.l lea.l move.l move.l clr.l movea.l jmp")
    # The bridge emits state using A2 until it fetches the next code pointer from A3.
    for step in steps[:-2]:
        if any(operand.reg == A3 or operand.mem.base_reg == A3 for operand in step.operands):
            raise ValueError("unexpected cursor effect in the layer continuation")
    fetch, jump = steps[-2:]
    if (not post_increment(fetch.operands[0], A3) or not paths._register(fetch.operands[1], A0)
            or jump.operands[0].address_mode != mem.REG_INDIRECT or jump.operands[0].reg != A0):
        raise ValueError("layer continuation does not fetch and jump to emitted address")
    return result, continuation


def packed_word(first, second, multiplier):
    return mem.signed(mem.signed(first, 8) * multiplier + mem.signed(second, 8), 16)


def verify_memory_map(raw):
    if alignment.sha(raw) != MEMORY_MAP_SHA256:
        raise ValueError("memory map differs from the pinned PC1X-065 evidence")
    return json.loads(raw)


def investigate(archive, provenance_bytes, memory_map_bytes):
    provenance = board.verify_provenance(provenance_bytes)
    memory_map = verify_memory_map(memory_map_bytes)
    frames = alignment.data_blocks(archive)
    blocks = [alignment.aligned_block(frame, i * alignment.BLOCK_SIZE) for i, frame in enumerate(frames, 1)]
    image = cpu.Image(b"".join(block[4:-4] for block in blocks), int.from_bytes(blocks[0][:4], "big"))
    image_hash = alignment.sha(image.data)
    if (provenance.get("visibility") != "local_only" or provenance["summary"]["os_version"] != "2.02"
            or memory_map["summary"]["os_version"] != "2.02"
            or provenance["summary"]["source_sha256"]["decoded_image"] != image_hash
            or memory_map["summary"]["decoded_image_sha256"] != image_hash):
        raise ValueError("both local inputs must refer to the same OS 2.02 image")
    data = provenance["details"]
    native = data["native_loader"]
    handlers = {tag: handler for module in native["native_registrations"] for tag, _, handler in module["writes"]}
    tag = 0x40
    conversion = describe_conversion(image, handlers[tag])
    callback = describe_callback(image, conversion["callback"])
    references = board.dispatch_references(image, native["native_header_guard"]["site"])
    table_offset, = {offset for _, offset, indexed in references if indexed}
    a5 = memory_map["startup"]["a5"]
    table_begin, table_end = memory_map["slot_table"]
    if a5 + table_offset != table_begin or not table_begin <= table_begin + 4 * tag < table_end:
        raise ValueError("the new handler does not share the proven tag dispatch")
    calls, continuation = layer_calls(image, handlers[0x09], table_offset)
    first_object, last_object = native["factory_objects"][0], native["factory_objects"][-1]
    code_image = cpu.Image(image.data, image.base,
                           ((first_object["address"], last_object["address"] + last_object["size"]),))
    binding = runtime.trace(code_image, data, handlers[0x09])
    for dsp in board.DSP_TAGS:
        handler = native["cursor_only_handlers"][str(dsp)]
        if board.cursor_advance(image, handler) != 15:
            raise ValueError("unexpected behavior in layer DSP handler")

    width = native["initialized_tag_sizes"][str(tag)]
    programs = alignment.primary_records(image.data)
    rows = native["traversals"]
    counts, values, witnesses = Counter(), set(), []
    for number, (raw, row) in enumerate(zip(programs.values(), rows, strict=True), 1):
        if row["record_number"] != number:
            raise ValueError("derived positions belong to a different Program")
        for following in row["predicted"]:
            start = following - width
            first = start + conversion["offset_from_tag"]
            second = first + conversion["pair_stride"]
            if (not 0 <= start < first < second < following or following + 48 > len(raw)
                    or raw[start] != tag or tuple(raw[following:following + 48:16]) != board.DSP_TAGS):
                raise ValueError("conversion input is not the bounded block before the DSP descriptor")
            value = packed_word(raw[first], raw[second], conversion["multiplier"])
            values.add(value)
            counts[row["partition"]] += 1
            witnesses.append(dict(program=row["record_number"], partition=row["partition"], block=start,
                                  inputs=[first, second], signed_word=value))
    summary = dict(os_version="2.02", visibility="aggregate", decoded_image_sha256=image_hash,
                   indexed_dispatch_sites=sum(indexed for _, _, indexed in references),
                   layer_tag_calls=len(calls), layer_dsp_cursor_only_calls=len(board.DSP_TAGS),
                   tested_adjacent_blocks_by_partition=dict(sorted(counts.items())),
                   unique_word_values=len(values), negative_word_values=sum(value < 0 for value in values),
                   signed_conversion=dict(multiplier=conversion["multiplier"], output_bits=16),
                   adjacent_continuation_uses_emitted_pointer=True, emitted_callback_reads_signed_word=True,
                   runtime_object_entry_binding_verified=True,
                   midi_note_on_reaches_object_reader=True,
                   matching_compiler_object_table_calls=len(binding["matching_compile_callers"]),
                   matching_runtime_object_table_calls=len(binding["matching_runtime_callers"]),
                   verified_filter_coarse_reads=0)
    return summary, dict(summary=summary, conversion=conversion, callback=callback, layer_calls=calls,
                         continuation=continuation, runtime_object_binding=binding, witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("provenance", type=Path)
    parser.add_argument("memory_map", type=Path)
    parser.add_argument("--local-output", type=Path)
    args = parser.parse_args()
    inputs = (args.archive, args.provenance, args.memory_map)
    try:
        if args.local_output:
            new_output(args.local_output, private=True, inputs=inputs)
        result, private = investigate(args.archive, args.provenance.read_bytes(), args.memory_map.read_bytes())
        if args.local_output:
            write_json(args.local_output, private, private=True, inputs=inputs)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
