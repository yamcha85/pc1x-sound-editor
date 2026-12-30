"""Bounded OS 1.01 FUN update replay; all writes stay in scratch memory."""

import hashlib

from tools.decode_pc1x_lfo_firmware import FACTORY_101_SHA256

from . import cpu32_layer_replay as machine
from . import cpu32_trace as cpu
from . import pc1x_rom_loader as rom

BASE = 65536
SCRATCH = 0x01000000
PROGRAM = SCRATCH + 0x6000
STREAM = SCRATCH + 0x8000
REGIONS = ((SCRATCH, SCRATCH + 0x10000),)
SUPPORTED = frozenset((1, 2, 3, 4, 6, 9, 18, 31, 32, 37, 39, 41, 42, 43, 55, 64, 68, 70))


class FunUpdateSimulator:
    """Resolve callbacks from the pinned local image and execute one update."""

    def __init__(self, data):
        if hashlib.sha256(data).hexdigest() != FACTORY_101_SHA256:
            raise ValueError("FUN updates require the pinned PC1X OS 1.01 image")
        image = cpu.Image(data, BASE, ())
        _, records = rom.scan_region(image, BASE + 528526, len(data) - 528526, header_size=0)
        family = {record.ident: record for record in records if record.family == 115}
        if len(family) != 52 or not SUPPORTED <= family.keys():
            raise ValueError("Unexpected FUN resource directory")
        callbacks = {}
        for code in SUPPORTED:
            record = family[code]
            pos = record.address - BASE
            body = pos + 4 + int.from_bytes(data[pos + 4:pos + 6], "big")
            entry = body + int.from_bytes(data[body:body + 2], "big")
            if not pos + 6 < body < entry < pos + record.size:
                raise ValueError("Invalid FUN resource entry")
            ins = image.decode(BASE + entry)
            callback = cpu.absolute_operand(ins, ins.operands[0]) if ins is not None else None
            if ins is None or ins.mnemonic != "lea.l" or callback is None or image.decode(callback) is None:
                raise ValueError("Unresolved FUN update callback")
            callbacks[code] = callback
        self._image = image
        self._callbacks = callbacks

    def update(self, code, input_a, input_b, previous):
        if type(code) is not int or code not in self._callbacks:
            raise ValueError("FUN update is not supported for this function")
        if any(type(value) is not int or not -32768 <= value <= 32767
               for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        if type(previous) is not int or not 0 <= previous <= 0xffffffff:
            raise ValueError("FUN accumulator must be an unsigned 32-bit integer")
        state = machine.Replay(self._image, REGIONS, {machine.A3: STREAM})
        source_a = state.store(PROGRAM + 0x200, 2, input_a & 0xffff)
        source_b = state.store(PROGRAM + 0x204, 2, input_b & 0xffff)
        state.store(STREAM, 4, PROGRAM + 0x200)
        state.store(STREAM + 4, 4, PROGRAM + 0x204)
        previous_writer = state.store(STREAM + 8, 4, previous)
        state.accesses.clear()

        def result_writes():
            return [event for event in state.accesses if event.kind == "write" and event.address == STREAM + 8]

        state.run(self._callbacks[code], lambda _, site: bool(result_writes()), limit=60)
        writes = result_writes()
        if len(writes) != 1 or writes[0].width != 4 or writes[0].known_bits & 0xffff0000 != 0xffff0000:
            raise ValueError("FUN update result is unresolved")
        for address, writer in ((PROGRAM + 0x200, source_a), (PROGRAM + 0x204, source_b)):
            reads = [event for event in state.accesses if event.kind == "read" and event.address == address]
            if any(len(event.last_writers) != 2 or any(w is not writer for w in event.last_writers)
                   for event in reads):
                raise ValueError("FUN update source provenance is unresolved")
        prior_reads = [event for event in state.accesses if event.kind == "read" and event.address == STREAM + 8]
        if any(not event.last_writers or any(w is not previous_writer for w in event.last_writers)
               for event in prior_reads):
            raise ValueError("FUN update state provenance is unresolved")
        result = writes[0]
        high = (result.value >> 16) & 0xffff
        low = result.value & 0xffff if result.known_bits & 0xffff == 0xffff else None
        return high - 65536 if high >= 32768 else high, low, result.known_bits
