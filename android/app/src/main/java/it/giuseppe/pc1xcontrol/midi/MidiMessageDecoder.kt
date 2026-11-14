package it.giuseppe.pc1xcontrol.midi

data class DecodedMidiMessage(
    val title: String,
    val details: List<String>,
)

object MidiMessageDecoder {
    fun decode(bytes: ByteArray): DecodedMidiMessage {
        if (bytes.isEmpty()) return DecodedMidiMessage("Empty message", emptyList())

        val status = bytes[0].toInt() and 0xFF
        if (status == 0xF0) {
            return DecodedMidiMessage(
                title = "System Exclusive (SysEx)",
                details = listOf("Length: ${bytes.size} bytes"),
            )
        }

        if (status < 0x80) {
            return DecodedMidiMessage("Unknown MIDI data", emptyList())
        }

        val channel = (status and 0x0F) + 1
        val data1 = bytes.getOrNull(1)?.toInt()?.and(0x7F)
        val data2 = bytes.getOrNull(2)?.toInt()?.and(0x7F)

        return when (status and 0xF0) {
            0x80 -> DecodedMidiMessage(
                "Note Off",
                listOfNotNull("Channel: $channel", data1?.let { "Note: $it" }, data2?.let { "Velocity: $it" }),
            )
            0x90 -> {
                val isNoteOff = data2 == 0
                DecodedMidiMessage(
                    if (isNoteOff) "Note Off (Note On velocity 0)" else "Note On",
                    listOfNotNull("Channel: $channel", data1?.let { "Note: $it" }, data2?.let { "Velocity: $it" }),
                )
            }
            0xB0 -> DecodedMidiMessage(
                "Control Change",
                listOfNotNull("Channel: $channel", data1?.let { "Controller: $it" }, data2?.let { "Value: $it" }),
            )
            0xC0 -> DecodedMidiMessage(
                "Program Change",
                listOfNotNull("Channel: $channel", data1?.let { "Program: $it" }),
            )
            0xD0 -> DecodedMidiMessage(
                "Channel Pressure",
                listOfNotNull("Channel: $channel", data1?.let { "Pressure: $it" }),
            )
            0xE0 -> {
                val rawValue = if (data1 != null && data2 != null) data1 or (data2 shl 7) else null
                DecodedMidiMessage(
                    "Pitch Bend",
                    listOfNotNull(
                        "Channel: $channel",
                        rawValue?.let { "Value: $it" },
                        rawValue?.let { "Centered: ${it - 8192}" },
                    ),
                )
            }
            else -> DecodedMidiMessage("Unknown MIDI message", emptyList())
        }
    }
}

fun ByteArray.toHexString(): String = joinToString(" ") { "%02X".format(it.toInt() and 0xFF) }
