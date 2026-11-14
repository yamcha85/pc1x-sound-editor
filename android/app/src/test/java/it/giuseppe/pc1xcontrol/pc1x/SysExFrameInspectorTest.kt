package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class SysExFrameInspectorTest {
    @Test
    fun identifiesThreeByteManufacturerWithoutDecodingPayload() {
        val report = SysExFrameInspector.inspect(byteArrayOf(0xF0.toByte(), 0, 1, 2, 0x10, 0xF7.toByte()))

        assertTrue(report.validFraming)
        assertTrue(report.validSevenBitData)
        assertEquals("Three-byte manufacturer ID 00 01 02", report.manufacturerDescription)
        assertEquals(4, report.payloadOffset)
        assertEquals(1, report.payloadLength)
    }

    @Test
    fun rejectsInvalidFramingAndPreservesPreview() {
        val report = SysExFrameInspector.inspect(byteArrayOf(0x01, 0x02))

        assertFalse(report.validFraming)
        assertEquals("Invalid F0 ... F7 framing", report.manufacturerDescription)
        assertEquals("01 02", report.hexPreview)
    }

    @Test
    fun flagsStatusBytesInsideSysExAsCorruption() {
        val report = SysExFrameInspector.inspect(byteArrayOf(0xF0.toByte(), 0x07, 0, 0x90.toByte(), 1, 0xF7.toByte()))

        assertTrue(report.validFraming)
        assertFalse(report.validSevenBitData)
        assertEquals(3, report.firstInvalidDataOffset)
        assertEquals("Kurzweil manufacturer ID 07", report.manufacturerDescription)
    }
}
