package it.giuseppe.pc1xcontrol.midi

/** USB MIDI 1.0 event packets, including the CH345 receive SysEx quirk used by Linux. */
class UsbMidiPackets(private val ch345: Boolean = false) {
    private var inSysEx = false
    private var lastCin = 0

    fun decode(packet: ByteArray, count: Int = packet.size): ByteArray {
        val result = ArrayList<Byte>()
        for (offset in 0 until count - 3 step 4) {
            val header = packet[offset].toInt() and 0xff
            if (header == 0) continue
            var cin = header and 15
            if (ch345 && inSysEx && cin == lastCin &&
                (packet[offset + 1 + if (cin == 6) 1 else 0].toInt() and 0x80) == 0
            ) cin = 4
            val length = LENGTHS[cin]
            repeat(length) { result.add(packet[offset + 1 + it]) }
            if (cin != 15) {
                inSysEx = cin == 4
                if (!inSysEx) lastCin = cin
            }
        }
        return result.toByteArray()
    }

    companion object {
        private val LENGTHS = intArrayOf(0, 0, 2, 3, 3, 1, 2, 3, 3, 3, 3, 3, 2, 2, 3, 1)

        fun encode(message: ByteArray, cable: Int): List<ByteArray> {
            require(cable in 0..15)
            require(message.isNotEmpty())
            val status = message[0].toInt() and 0xff
            if (status == 0xf0) {
                require(message.last() == 0xf7.toByte())
                return message.toList().chunked(3).mapIndexed { index, chunk ->
                    val final = (index + 1) * 3 >= message.size
                    val cin = if (final) 4 + chunk.size else 4
                    byteArrayOf(((cable shl 4) or cin).toByte(),
                        chunk[0], chunk.getOrElse(1) { 0 }, chunk.getOrElse(2) { 0 })
                }
            }
            val cin = when (status) {
                in 0x80..0xef -> status shr 4
                0xf1, 0xf3 -> 2
                0xf2 -> 3
                else -> 15
            }
            require(message.size == LENGTHS[cin]) { "Expected one complete MIDI message" }
            return listOf(byteArrayOf(((cable shl 4) or cin).toByte(), message[0],
                message.getOrElse(1) { 0 }, message.getOrElse(2) { 0 }))
        }
    }
}
