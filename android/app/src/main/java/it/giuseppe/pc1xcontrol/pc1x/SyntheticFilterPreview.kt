package it.giuseppe.pc1xcontrol.pc1x

/** A toy decoded body, used only to illustrate a reported candidate offset. */
internal object SyntheticFilterPreview {
    data class Context(
        val os: String,
        val program: String,
        val layerIndex: Int,
        val algorithm: String?,
        val identityVerified: Boolean,
    )
    data class Result(val accepted: Boolean, val before: Int?, val proposed: Int?) {
        val writable get() = false
        val exportAllowed get() = false
        val midiAllowed get() = false
    }

    fun inspect(body: ByteArray, context: Context, candidate: Int?): Result {
        val supported = context.os == "1.01" && context.program == "Synthetic Solar Lead" &&
            context.layerIndex == 0 && context.algorithm == "SYNTHETIC_UNKNOWN" &&
            context.identityVerified && body.size == 1218 && candidate in listOf(0xF4, 0x00)
        if (!supported) return Result(false, null, null)
        val decoded = ResearchProgramCodec.body(body)
        if (decoded.layers.size != 4 || (body[474].toInt() and 0xff) != 0xF4) {
            return Result(false, null, null)
        }
        return Result(true, body[474].toInt() and 0xff, candidate)
    }
}
