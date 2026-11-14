package it.giuseppe.pc1xcontrol.midi

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Test

class UsbMidiPacketsTest {
    @Test fun programChangeUsesTwoDataBytesAndSelectedCable() {
        val packets = UsbMidiPackets.encode(byteArrayOf(0xc0.toByte(), 5), 1)
        assertEquals(1, packets.size)
        assertArrayEquals(byteArrayOf(0x1c, 0xc0.toByte(), 5, 0), packets.single())
    }

    @Test fun decodesSeveralPacketsWithoutPadding() {
        val bytes = UsbMidiPackets().decode(byteArrayOf(
            9, 0x90.toByte(), 60, 100, 12, 0xc0.toByte(), 5, 0))
        assertArrayEquals(byteArrayOf(0x90.toByte(), 60, 100, 0xc0.toByte(), 5), bytes)
    }

    @Test fun sysExEndPacketsHaveCorrectCinForAllLengths() {
        for (length in 2..10) {
            val message = ByteArray(length) { 1 }.also { it[0] = 0xf0.toByte(); it[length - 1] = 0xf7.toByte() }
            val packets = UsbMidiPackets.encode(message, 0)
            assertEquals(5 + (length - 1) % 3, packets.last()[0].toInt())
            assertArrayEquals(message, UsbMidiPackets().decode(packets.flatMap { it.toList() }.toByteArray()))
        }
    }

    @Test fun ch345ReusedCinInsideSysExDoesNotDropBytes() {
        val codec = UsbMidiPackets(ch345 = true)
        codec.decode(byteArrayOf(9, 0x90.toByte(), 60, 100))
        val bytes = codec.decode(byteArrayOf(4, 0xf0.toByte(), 7, 1, 9, 2, 3, 4, 5, 0xf7.toByte(), 0, 0))
        assertArrayEquals(byteArrayOf(0xf0.toByte(), 7, 1, 2, 3, 4, 0xf7.toByte()), bytes)
    }
}
