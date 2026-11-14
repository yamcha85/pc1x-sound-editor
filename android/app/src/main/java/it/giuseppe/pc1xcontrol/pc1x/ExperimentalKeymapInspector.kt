package it.giuseppe.pc1xcontrol.pc1x

data class ExperimentalKeymapCandidate(val layer: Int, val id: Int, val name: String?)

/** Read-only candidates, cross-checked against PC1X captures and PC2 reference data. */
object ExperimentalKeymapInspector {
    private val observedNames = mapOf(
        16 to "Piano 440 f L",
        18 to "Piano 440 mf L",
        20 to "Piano 440 mp L",
        110 to "Stereo Strings",
        174 to "Sawtooth Wave",
        177 to "Saw Wave Dullest",
    )

    fun inspect(bytes: ByteArray): List<ExperimentalKeymapCandidate>? {
        val body = ExperimentalProgramBodyDecoder.decode(bytes) ?: return null
        return (0 until 4).map { index ->
            val offset = 452 + index * 232
            val id = ((body[offset].toInt() and 0xFF) shl 8) or (body[offset + 1].toInt() and 0xFF)
            ExperimentalKeymapCandidate(index + 1, id, observedNames[id])
        }
    }
}
