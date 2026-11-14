package it.giuseppe.pc1xcontrol.pc1x

/** Read-only values from the observed 1218-byte PC1X Program body. */
data class ExperimentalFxReport(
    val fxAId: Int,
    val fxAName: String?,
    val fxBId: Int,
    val fxBName: String?,
    val routing: String?,
    val knownParameters: List<String>,
)

object ExperimentalFxInspector {
    /** Returns null for unverified shapes, a candidate sum mismatch, or invalid bit packing. */
    fun inspect(bytes: ByteArray): ExperimentalFxReport? {
        val decoded = ExperimentalProgramBodyDecoder.decode(bytes) ?: return null
        fun raw(offset: Int) = decoded[offset].toInt() and 0xFF
        fun observed(value: Int, labels: Map<Int, String>) = labels[value] ?: "raw $value (unmapped)"
        val fxA = (raw(44) shl 8) or raw(45)
        val fxB = raw(49)
        val parameters = mutableListOf<String>()
        if (fxA == 200) {
            parameters += "FX-A Mix Chorus: ${observed(raw(56), mapOf(0 to "0%", 50 to "50%", 100 to "100%"))}"
            parameters += "FX-A Mix Delay: ${observed(raw(58), mapOf(30 to "30%", 38 to "38%"))}"
        }
        if (fxB == 18) {
            parameters += "FX-B Rvrb Time: ${observed(raw(60), mapOf(5 to "1.0s", 14 to "1.9s", 20 to "3.0s", 27 to "5.0s"))}"
            parameters += "FX-B HF Damping: ${observed(raw(61), mapOf(57 to "440Hz", 69 to "880Hz", 71 to "988Hz", 99 to "4978Hz", 119 to "15804Hz"))}"
            parameters += "FX-B Size Scale: ${observed(raw(62), mapOf(10 to "0.50x", 20 to "1.00x", 30 to "1.50x"))}"
            parameters += "FX-B Density: ${observed(raw(63), mapOf(10 to "0.50x", 20 to "1.00x", 30 to "1.50x"))}"
        }
        return ExperimentalFxReport(
            fxAId = fxA,
            fxAName = mapOf(102 to "4-Tap Delay", 200 to "Basic Chorus Delay", 335 to "Synth Distortion")[fxA],
            fxBId = fxB,
            fxBName = mapOf(17 to "Brass Chamber", 18 to "Sax Chamber", 21 to "Grandiose Hall")[fxB],
            routing = mapOf(1 to "FX-A", 2 to "FX-B", 3 to "Both")[raw(55)],
            knownParameters = parameters,
        )
    }
}
