package it.giuseppe.pc1xcontrol.midi

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Test

class MidiStreamParserTest {
    @Test
    fun parsesSplitMessagesAndRunningStatus() {
        val messages = mutableListOf<ByteArray>()
        val parser = MidiStreamParser(messages::add)

        parser.accept(byteArrayOf(0x90.toByte(), 60))
        parser.accept(byteArrayOf(100, 61, 0))

        assertEquals(2, messages.size)
        assertArrayEquals(byteArrayOf(0x90.toByte(), 60, 100), messages[0])
        assertArrayEquals(byteArrayOf(0x90.toByte(), 61, 0), messages[1])
    }

    @Test
    fun preservesSysExAndExtractsRealtime() {
        val messages = mutableListOf<ByteArray>()
        val parser = MidiStreamParser(messages::add)

        parser.accept(byteArrayOf(0xF0.toByte(), 0x07, 0x01, 0xF8.toByte(), 0x02, 0xF7.toByte()))

        assertEquals(2, messages.size)
        assertArrayEquals(byteArrayOf(0xF8.toByte()), messages[0])
        assertArrayEquals(byteArrayOf(0xF0.toByte(), 0x07, 0x01, 0x02, 0xF7.toByte()), messages[1])
    }

    @Test
    fun discardsOversizedSysExAndRecoversAfterTerminator() {
        val messages = mutableListOf<ByteArray>()
        val parser = MidiStreamParser(messages::add, maxSysExBytes = 5)

        parser.accept(byteArrayOf(0xF0.toByte(), 1, 2, 3, 4, 5, 6))
        parser.accept(byteArrayOf(0xF8.toByte(), 7, 0xF7.toByte(), 0x90.toByte(), 60, 100))

        assertEquals(2, messages.size)
        assertArrayEquals(byteArrayOf(0xF8.toByte()), messages[0])
        assertArrayEquals(byteArrayOf(0x90.toByte(), 60, 100), messages[1])
    }

    @Test
    fun decodesPitchBendAroundCenter() {
        val decoded = MidiMessageDecoder.decode(byteArrayOf(0xE0.toByte(), 0, 64))
        assertEquals("Pitch Bend", decoded.title)
        assertEquals("Centered: 0", decoded.details.last())
    }
}
