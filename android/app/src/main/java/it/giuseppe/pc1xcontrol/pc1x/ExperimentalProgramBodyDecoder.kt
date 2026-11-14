package it.giuseppe.pc1xcontrol.pc1x

/** Shared read-only decoder for the two observed 1218-byte PC1X Program shapes. */
internal object ExperimentalProgramBodyDecoder {
    fun decode(bytes: ByteArray): ByteArray? {
        val program = ExperimentalProgramInspector.inspect(bytes) ?: return null
        if (!program.candidateSumMatches) return null
        val size = ((bytes[9].toInt() and 0x7F) shl 14) or
            ((bytes[10].toInt() and 0x7F) shl 7) or (bytes[11].toInt() and 0x7F)
        if (size != 1218 || bytes[program.nameTerminatorOffset + 1] != 1.toByte()) return null
        val encoded = bytes.copyOfRange(program.nameTerminatorOffset + 2, bytes.size - 2)
        if (encoded.size != (size * 8 + 6) / 7) return null
        val decoded = ByteArray(size)
        var accumulator = 0
        var bits = 0
        var cursor = 0
        for (byte in encoded) {
            accumulator = (accumulator shl 7) or (byte.toInt() and 0x7F)
            bits += 7
            if (bits >= 8) {
                bits -= 8
                if (cursor >= size) return null
                decoded[cursor++] = ((accumulator shr bits) and 0xFF).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        if (cursor != size || accumulator != 0) return null
        return decoded
    }
}
