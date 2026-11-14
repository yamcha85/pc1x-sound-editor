package it.pc1x.offline

data class Field(val name: String, val offset: Int, val raw: Int, val tier: String, val sample: String?) {
    init { require(offset in 0..231 && raw in 0..255) }
    val rawHex: String get() = "%02X".format(raw)
}
data class Layer(val number: Int, val fields: List<Field>) {
    val baseOffset: Int get() = 290 + (number - 1) * 232
}
data class Program(val name: String, val layers: List<Layer>)

/** Sample labels are observations from PC2 editor, never PC1X confirmation. */
fun field(offset: Int, raw: Int): Field = when (offset) {
    183 -> Field("DSP1 candidate", offset, raw, "EDITOR_PC2 / alignment candidate", mapOf(2 to "2POLE LOWPASS", 3 to "BANDPASS FILT", 4 to "NOTCH FILTER", 0x33 to "PARA MID")[raw])
    199 -> Field("DSP2 candidate", offset, raw, "CANDIDATE", null) // context is not independently confirmed
    226 -> Field("Amp Pad candidate", offset, raw, "EDITOR_PC2 / alignment candidate", mapOf(0 to "0 dB", 1 to "6 dB", 2 to "12 dB")[raw])
    227 -> Field("Shared byte; bit 0x04 unknown", offset, raw, "CANDIDATE", null)
    else -> Field("Unknown", offset, raw, "CANDIDATE", null)
}
fun syntheticProgram(count: Int): Program {
    require(count == 1 || count == 4)
    return Program("Synthetic $count layer${if (count == 1) "" else "s"}", (1..count).map { n ->
        Layer(n, listOf(field(183, if (n == 1) 2 else 0x7f), field(199, 0x1b), field(226, (n - 1) % 3), field(227, 0xfe)))
    })
}
