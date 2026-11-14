package it.giuseppe.pc1xcontrol.pc1x

/** Experimental observed form only. Does not emit, mutate or transmit Programs. */
object ResearchProgramCodec {
    data class RawField(val relativeOffset: Int, val absoluteOffset: Int, val value: Int, val evidence: String = "PC1X_ALIGNMENT_CANDIDATE")
    data class Layer(val number: Int, val fields: List<RawField>)
    data class Decoded(val name: String?, val checksumValidated: Boolean, val layers: List<Layer>)
    private val sizes = setOf(522, 754, 986, 1218)
    private fun u(b: Byte) = b.toInt() and 0xff

    fun body(input: ByteArray): Decoded {
        require(input.size in sizes) { "unsupported body size" }
        val layers = (0 until (input.size - 290) / 232).map { i ->
            val base = 290 + i * 232
            Layer(i + 1, listOf(183, 199, 226, 227).map { rel -> RawField(rel, base + rel, u(input[base + rel])) })
        }
        return Decoded(null, false, layers)
    }


    /** Internal snapshot: decoded bytes and prefix are fresh arrays, not input aliases. */
    internal class ObservedFrame(
        val decoded: Decoded, val decodedBody: ByteArray, val prefix: ByteArray
    )

    /** For offline comparisons only; not a serializer or general Kurzweil decoder. */
    internal fun parseObservedFrame(input: ByteArray): ObservedFrame {
        require(input.size in 17..1500) { "invalid frame length" }
        val b = input.map(::u)
        require(b.first() == 0xf0 && b.last() == 0xf7 && b.subList(1, b.lastIndex).all { it < 128 }) { "invalid framing" }
        // Only the nine-byte research Program prefix is recognized; no universal SysEx claim.
        require(b.subList(0, 9) == listOf(0xF0, 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A, 0x01, 0x02)) {
            "unsupported header"
        }
        val size = (b[9] shl 14) or (b[10] shl 7) or b[11]
        require(size in sizes) { "unsupported size" }
        val end = (13 until b.lastIndex - 1).firstOrNull { b[it] == 0 } ?: throw IllegalArgumentException("missing name terminator")
        require(end > 13 && b.subList(13, end).all { it in 32..126 } && b[end + 1] == 1) { "invalid name or form" }
        val packedLength = (size * 8 + 6) / 7
        val packedStart = b.size - packedLength - 2
        require(packedStart == end + 2) { "invalid packed length" }
        val packed = b.subList(packedStart, b.size - 2)
        require((packed.sum() and 127) == b[b.lastIndex - 1]) { "checksum" }
        val out = ByteArray(size)
        var accumulator = 0; var bits = 0; var written = 0
        for (value in packed) {
            accumulator = (accumulator shl 7) or value; bits += 7
            if (bits >= 8) {
                bits -= 8
                require(written < size) { "decoded overflow" }
                out[written++] = ((accumulator shr bits) and 255).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        require(written == size && accumulator == 0) { "invalid padding" }

        val name = b.subList(13, end).map { it.toChar() }.joinToString("")
        return ObservedFrame(body(out).copy(name = name, checksumValidated = true),
            out, input.copyOfRange(0, packedStart))
    }


    fun frame(input: ByteArray): Decoded = parseObservedFrame(input).decoded

    /** Compact read-only research output for the existing capture inspector. */
    fun describeFrame(input: ByteArray): String {
        val decoded = try { frame(input) } catch (_: IllegalArgumentException) {
            return "RESEARCH LAYER VIEW · unsupported or invalid observed Program frame"
        }
        return buildString {
            appendLine("RESEARCH LAYER VIEW · ${decoded.name} · ${decoded.layers.size} layer(s)")
            appendLine("Observed packed checksum matches; PC1X alignment is a candidate, OS 2.02 unverified.")
            decoded.layers.forEach { layer ->
                appendLine("Layer ${layer.number} · raw candidates (body offset / layer offset)")
                layer.fields.forEach { field ->
                    appendLine("  ${field.absoluteOffset} / +${field.relativeOffset}: %02X · %s".format(field.value, field.evidence))
                }
            }
            append("Shared byte +227 is not fully decoded; bit 0x04 remains unknown.")
        }
    }
}
