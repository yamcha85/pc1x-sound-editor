package it.pc1x.offline

/** UI-facing state is independent of Compose and storage APIs. */
data class ViewerState(val programs: List<Program> = emptyList(), val error: String? = null)

/** Generates synthetic bytes locally. No real-file access, network, or MIDI. */
class SyntheticRepository {
    fun load(): ViewerState = decode(listOf(1, 4).map { count ->
        val bytes = ByteArray(290 + 232 * count)
        repeat(count) { i ->
            val base = 290 + i * 232
            bytes[base + 183] = (if (i == 0) 2 else 0x7f).toByte()
            bytes[base + 199] = 0x1b
            bytes[base + 226] = (i % 3).toByte()
            bytes[base + 227] = 0xfe.toByte()
        }
        bytes
    })

    fun decode(bodies: List<ByteArray>): ViewerState = try {
        ViewerState(programs = bodies.map { bytes ->
            val decoded = ReadOnlyCodec.body(bytes)
            Program("Synthetic ${decoded.layers.size} layer${if (decoded.layers.size == 1) "" else "s"}",
                decoded.layers.map { layer ->
                    Layer(layer.number, layer.fields.map { raw ->
                        Field("Raw candidate +${raw.relativeOffset}", raw.relativeOffset, raw.value, raw.evidence, null)
                    })
                })
        })
    } catch (error: IllegalArgumentException) {
        ViewerState(error = "Synthetic data could not be decoded: ${error.message}")
    }
}
