package it.giuseppe.pc1xcontrol.pc1x

/** Observations from two captured User Programs; not a PC1X protocol specification. */
data class ExperimentalProgramReport(
    val name: String,
    val modWheel: Int,
    val knobC: Int,
    val knobD: Int,
    val sw2: Int,
    val sw4: Int,
    val nameTerminatorOffset: Int,
    val candidateSumMatches: Boolean,
)

object ExperimentalProgramInspector {
    private val prefix = byteArrayOf(0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A)
    private val observedBlockPrefix = byteArrayOf(0x01, 0x04, 0x01, 0x20, 0x40, 0x11, 0x5C, 0x62)

    /** Returns null for anything outside the two observed shapes, including malformed frames. */
    fun inspect(bytes: ByteArray): ExperimentalProgramReport? {
        val frame = SysExFrameInspector.inspect(bytes)
        if (!frame.validFraming || !frame.validSevenBitData || bytes.size < 64) return null
        if (!bytes.copyOfRange(0, prefix.size).contentEquals(prefix)) return null
        // The exact names and lengths bound this first version to the collected evidence.
        val name = when (bytes.size) {
            1419 -> "Solar Lead"
            1424 -> "Piano & Strings"
            else -> return null
        }
        val nameBytes = name.toByteArray(Charsets.US_ASCII)
        val nameOffset = 13
        val end = nameOffset + nameBytes.size
        if (!bytes.copyOfRange(nameOffset, end).contentEquals(nameBytes) || bytes[end] != 0.toByte()) return null
        if (!bytes.copyOfRange(end + 1, end + 1 + observedBlockPrefix.size).contentEquals(observedBlockPrefix)) return null
        fun unsigned(index: Int) = bytes[index].toInt() and 0x7F
        val cHigh = unsigned(end + 11)
        val sharedCd = unsigned(end + 12)
        val sharedDSw2 = unsigned(end + 13)
        val sw2Low = unsigned(end + 14)
        val sw4High = unsigned(end + 15)
        val sw4Low = unsigned(end + 16)
        return ExperimentalProgramReport(
            name = name,
            modWheel = unsigned(end + 17),
            knobC = ((cHigh and 0x1F) shl 2) or ((sharedCd shr 5) and 0x03),
            knobD = ((sharedCd and 0x0F) shl 3) or ((sharedDSw2 shr 4) and 0x07),
            sw2 = ((sharedDSw2 and 0x07) shl 4) or ((sw2Low shr 3) and 0x0F),
            sw4 = ((sw4High and 0x01) shl 6) or ((sw4Low shr 1) and 0x3F),
            nameTerminatorOffset = end,
            // Experimental observation only: multiple possible ranges agree on the
            // current corpus. This is not an authenticity or integrity guarantee.
            candidateSumMatches = (bytes.sliceArray((end + 2) until (bytes.size - 2))
                .sumOf { it.toInt() and 0x7F } and 0x7F) == unsigned(bytes.size - 2),
        )
    }
}
