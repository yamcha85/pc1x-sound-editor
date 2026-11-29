"""Synthetic regression control for bounded A0 provenance classification.

No firmware, device, or proprietary data is used. Run as a module from the
repository root with the research environment's Python.
"""
from capstone import CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020, Cs
from . import cpu32_layer_replay as replay


def classify(insn, writes):
    """Mirror PC1X-113's observer rule; preserve additive provenance only."""
    if not any(register == replay.A0 for register, _ in writes):
        return "unchanged"
    if insn.mnemonic == "suba.l" and insn.op_str.replace(" ", "") == "a0,a0":
        return "overwritten"
    if (insn.mnemonic.startswith(("adda.", "suba."))
            and insn.op_str.replace(" ", "").endswith(",a0")):
        return "adjusted"
    return "overwritten"


def main():
    decoder = Cs(CS_ARCH_M68K, CS_MODE_M68K_020 | CS_MODE_BIG_ENDIAN)
    decoder.detail = True
    # Synthetic ADDA.W #2,A0; MOVEA.L #8192,A0; ADDA.L #1,A0.
    instructions = list(decoder.disasm(bytes.fromhex('d0fc0002207c00002000d1fc00000001'), 0x1000))
    assert len(instructions) == 3
    state = replay.Replay(None, (), {replay.A0: 0x1000})
    classifications = []
    for insn in instructions:
        writes = []
        state.register_observer = lambda register, site: writes.append((register, site))
        state.step(insn)
        classifications.append(classify(insn, writes))
    assert classifications == ['adjusted', 'overwritten', 'adjusted']
    assert state.read_register(replay.A0) == 0x2001
    # Once the assignment kills provenance, a later adjustment cannot restore it.
    provenance = True
    history = []
    for result in classifications:
        if result == 'overwritten':
            provenance = False
        history.append(provenance)
    assert history == [True, False, False]
    zero = list(decoder.disasm(bytes.fromhex('91c8'), 0x2000))
    assert len(zero) == 1
    writes = []
    state.register_observer = lambda register, site: writes.append((register, site))
    state.step(zero[0])
    assert state.read_register(replay.A0) == 0
    assert classify(zero[0], writes) == 'overwritten'
    print('PASS: additive propagation, overwrite detection, zero idiom, no resurrection')


if __name__ == '__main__':
    main()
