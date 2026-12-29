"""Bounded OS 1.01 FUN 20 initial replay; all writes stay in scratch memory."""

import hashlib

from tools.decode_pc1x_lfo_firmware import FACTORY_101_SHA256

from . import cpu32_layer_replay as machine
from . import cpu32_trace as cpu

BASE = 65536
SCRATCH = 0x01000000
GLOBALS = SCRATCH + 0x3000
PROGRAM = SCRATCH + 0x6000
VOICE = SCRATCH + 0xb000
STACK = SCRATCH + 0xf000
REGIONS = ((SCRATCH, SCRATCH + 0x10000),)


class Fun20Simulator:
    """Use the pinned local image and the firmware's own callback initializer."""

    def __init__(self, data):
        if hashlib.sha256(data).hexdigest() != FACTORY_101_SHA256:
            raise ValueError("FUN 20 requires the pinned PC1X OS 1.01 image")
        image = cpu.Image(data, BASE, ())
        registers = {machine.A5: GLOBALS, machine.A0: 0, machine.A1: 0,
                     machine.D0: 0, machine.SP: STACK}
        state = machine.Replay(image, REGIONS, registers)
        end = state.run(BASE + 533822, lambda _, site: site == BASE + 533842, limit=400)
        if end != BASE + 533842:
            raise ValueError("FUN 20 callback initializer did not finish")
        writes = [event for event in state.accesses
                  if event.kind == "write" and event.site == BASE + 533838]
        if len(writes) != 32:
            raise ValueError("Unexpected FUN 20 callback count")
        for index, event in enumerate(writes):
            if (event.address != GLOBALS - 0x570 + 4 * index or event.width != 4
                    or event.known_bits != 0xffffffff or image.decode(event.value) is None):
                raise ValueError("Invalid FUN 20 callback initializer")
        self._state = state
        self._writes = tuple(writes)

    def initial_high_word(self, input_a, input_b):
        if any(type(value) is not int or not -32768 <= value <= 32767
               for value in (input_a, input_b)):
            raise ValueError("FUN inputs must be signed 16-bit integers")
        slot = 16 + input_a // 2048
        registers = {machine.A5: GLOBALS, machine.A0: PROGRAM, machine.A2: VOICE,
                     machine.D0: 0, machine.D0 + 1: input_a & 0xffff, machine.SP: STACK}
        state = self._state.fork(registers=registers)
        state.store(PROGRAM, 2, input_b & 0xffff)
        state.accesses.clear()
        end = state.run(BASE + 533710, lambda _, site: site == BASE + 533734, limit=120)
        if end != BASE + 533734:
            raise ValueError("FUN 20 initial handler did not finish")
        reads = [event for event in state.accesses
                 if event.kind == "read" and event.site == BASE + 533724]
        if (len(reads) != 1 or reads[0].address != GLOBALS - 0x570 + 4 * slot
                or len(reads[0].last_writers) != 4
                or any(writer is not self._writes[slot] for writer in reads[0].last_writers)):
            raise ValueError("FUN 20 callback provenance is unresolved")
        results = [event for event in state.accesses
                   if event.kind == "write" and event.address == VOICE and event.width == 4]
        if len(results) != 1 or results[0].known_bits & 0xffff0000 != 0xffff0000:
            raise ValueError("FUN 20 initial result is unresolved")
        high = (results[0].value >> 16) & 0xffff
        return high - 65536 if high >= 32768 else high
