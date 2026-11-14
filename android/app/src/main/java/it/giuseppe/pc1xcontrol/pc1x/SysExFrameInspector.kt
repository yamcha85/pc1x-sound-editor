package it.giuseppe.pc1xcontrol.pc1x

/** Read-only framing information. It deliberately does not interpret any PC1X payload fields. */
data class SysExFrameReport(
    val validFraming: Boolean,
    val validSevenBitData: Boolean,
    val firstInvalidDataOffset: Int?,
    val byteCount: Int,
    val manufacturerDescription: String,
    val payloadOffset: Int?,
    val payloadLength: Int,
    val hexPreview: String,
)

object SysExFrameInspector {
    fun inspect(bytes: ByteArray): SysExFrameReport {
        val valid = bytes.size >= 2 && bytes.first() == 0xF0.toByte() && bytes.last() == 0xF7.toByte()
        if (!valid) return SysExFrameReport(false, false, null, bytes.size, "Invalid F0 ... F7 framing", null, 0, preview(bytes))

        val body = bytes.copyOfRange(1, bytes.size - 1)
        val firstInvalidDataOffset = body.indexOfFirst { (it.toInt() and 0x80) != 0 }
            .takeIf { it >= 0 }
            ?.plus(1)
        val first = body.firstOrNull()?.toInt()?.and(0xFF)
        val threeByte = first == 0 && body.size >= 3
        val description = when {
            first == null -> "Missing manufacturer ID"
            threeByte -> "Three-byte manufacturer ID 00 ${hex(body[1])} ${hex(body[2])}"
            first == 0 -> "Incomplete three-byte manufacturer ID"
            first == 0x7E -> "Universal Non-Real-Time SysEx"
            first == 0x7F -> "Universal Real-Time SysEx"
            first == 0x07 -> "Kurzweil manufacturer ID 07"
            else -> "One-byte manufacturer ID ${hex(body[0])}"
        }
        val payloadOffset = when {
            first == null -> null
            threeByte -> 4
            else -> 2
        }
        val payloadLength = if (payloadOffset == null) 0 else (bytes.size - 1 - payloadOffset).coerceAtLeast(0)
        return SysExFrameReport(
            validFraming = true,
            validSevenBitData = firstInvalidDataOffset == null,
            firstInvalidDataOffset = firstInvalidDataOffset,
            byteCount = bytes.size,
            manufacturerDescription = description,
            payloadOffset = payloadOffset,
            payloadLength = payloadLength,
            hexPreview = preview(bytes),
        )
    }

    private fun preview(bytes: ByteArray): String = bytes.take(PREVIEW_BYTES).joinToString(" ", transform = ::hex) +
        if (bytes.size > PREVIEW_BYTES) " …" else ""

    private fun hex(value: Byte): String = "%02X".format(value.toInt() and 0xFF)

    private const val PREVIEW_BYTES = 32
}
