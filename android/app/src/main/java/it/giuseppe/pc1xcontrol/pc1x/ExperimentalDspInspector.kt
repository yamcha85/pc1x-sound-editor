package it.giuseppe.pc1xcontrol.pc1x

data class ExperimentalDspLayer(
    val layer: Int,
    val algorithmId: Int,
    val functionIds: List<Int>,
)

/** Raw DSP descriptor IDs; their meanings depend on the algorithm context. */
object ExperimentalDspInspector {
    fun inspect(bytes: ByteArray): List<ExperimentalDspLayer>? {
        val body = ExperimentalProgramBodyDecoder.decode(bytes) ?: return null
        return (0 until 4).map { index ->
            val start = 290 + index * 232
            val ids = listOf(body[start + 183], body[start + 199], body[start + 215])
                .map { it.toInt() and 0xFF }
            ExperimentalDspLayer(index + 1, body[start + 180].toInt() and 0xFF, ids)
        }
    }
}
