package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ExperimentalFxInspectorTest {
    private fun catalog() = File("src/main/assets/pc1x-program-common-fx-observed.json")
        .readText(Charsets.UTF_8)

    @Test fun reportsOnlyDeclaredReferencePointsAndTheirRawCoordinates() {
        val frame = syntheticFrame(fxA = 200, mixChorus = 50, fxB = 18, reverbTime = 14)
        assertNotNull(ExperimentalProgramInspector.inspect(frame))
        assertNotNull(ExperimentalProgramBodyDecoder.decode(frame))
        val report = requireNotNull(ExperimentalFxInspector.inspect(
            frame,
            catalog(),
        ))
        val selector = report.fields.single { it.id == ExperimentalFxInspector.FXA_SELECTOR_ID }
        val chorus = report.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }
        val reverb = report.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }

        assertEquals(44, selector.offset)
        assertEquals(2, selector.width)
        assertEquals(200, selector.raw)
        assertEquals("Basic Chorus Delay", selector.referenceLabel)
        assertEquals("Solar Lead · User 001 · FX-A selection · OS reported 1.01", selector.referenceContext)
        assertTrue(selector.provenance.contains("PC1X-162"))

        assertEquals(56, chorus.offset)
        assertEquals(50, chorus.raw)
        assertEquals("50%", chorus.referenceLabel)
        assertEquals("Solar Lead · User 001 · FX-A 200 Basic Chorus Delay · OS reported 1.01", chorus.referenceContext)
        assertTrue(chorus.provenance.contains("PC1X-157"))
        assertTrue(chorus.dependency.orEmpty().contains("acoustic dB scale"))

        assertEquals(60, reverb.offset)
        assertEquals(14, reverb.raw)
        assertEquals("1.9 s", reverb.referenceLabel)
        assertTrue(reverb.provenance.contains("PC1X-159"))
        assertTrue(reverb.dependency.orEmpty().contains("without an independent holdout"))
        assertEquals("FX-A changes co-occurred with mix changes; initial return had residual differences.", selector.dependency)

        assertEquals(listOf(49, 55, 58, 61, 62, 63), report.additionalRawBytes.map { it.offset })
        assertTrue(report.additionalRawBytes.all { it.raw in 0..255 })
    }

    @Test fun onlyCatalogedSelectorAndParameterPointsReceiveReferences() {
        val selectorReferences = mapOf(102 to "4-Tap Delay", 200 to "Basic Chorus Delay", 335 to "Synth Distortion")
        selectorReferences.forEach { (raw, label) ->
            val report = requireNotNull(ExperimentalFxInspector.inspect(syntheticFrame(fxA = raw), catalog()))
            assertEquals(label, report.fields.single { it.id == ExperimentalFxInspector.FXA_SELECTOR_ID }.referenceLabel)
        }

        for (raw in listOf(0, 50, 100)) {
            val report = requireNotNull(ExperimentalFxInspector.inspect(
                syntheticFrame(fxA = 200, mixChorus = raw),
                catalog(),
            ))
            assertEquals("$raw%", report.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.referenceLabel)
        }
        for ((raw, label) in mapOf(5 to "1.0 s", 14 to "1.9 s", 20 to "3.0 s", 27 to "5.0 s")) {
            val report = requireNotNull(ExperimentalFxInspector.inspect(
                syntheticFrame(fxB = 18, reverbTime = raw),
                catalog(),
            ))
            assertEquals(label, report.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }.referenceLabel)
        }
    }

    @Test fun mismatchedSelectorContextsAndUnobservedValuesStayUnknown() {
        val mismatched = requireNotNull(ExperimentalFxInspector.inspect(
            syntheticFrame(fxA = 102, mixChorus = 50, fxB = 17, reverbTime = 14),
            catalog(),
        ))
        val chorus = mismatched.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }
        val reverb = mismatched.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }
        assertNull(chorus.referenceLabel)
        assertTrue(chorus.contextNote.orEmpty().contains("requires raw FX-A selector 200"))
        assertNull(reverb.referenceLabel)
        assertTrue(reverb.contextNote.orEmpty().contains("declared context is FX-B 18 Sax Chamber"))

        val unobserved = requireNotNull(ExperimentalFxInspector.inspect(
            syntheticFrame(fxA = 200, mixChorus = 51, fxB = 18, reverbTime = 15),
            catalog(),
        ))
        assertNull(unobserved.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.referenceLabel)
        assertNull(unobserved.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }.referenceLabel)
        assertNull(unobserved.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }.contextNote)
        val unknownSelector = requireNotNull(ExperimentalFxInspector.inspect(syntheticFrame(fxA = 999), catalog()))
        assertNull(unknownSelector.fields.single { it.id == ExperimentalFxInspector.FXA_SELECTOR_ID }.referenceLabel)
    }

    @Test fun rejectsCatalogThatWouldAuthorizeEditingOrChangeCoordinateScope() {
        assertNull(ExperimentalFxInspector.inspect(
            syntheticFrame(),
            catalog().replace("\"editing_authorized\": false", "\"editing_authorized\": true"),
        ))
        assertNull(ExperimentalFxInspector.inspect(syntheticFrame(), """{"schema_version":"wrong"}"""))
    }

    @Test fun refusesChangedSyntheticFrameWhenCandidateSumNoLongerMatches() {
        val frame = syntheticFrame()
        frame[100] = ((frame[100].toInt() + 1) and 0x7F).toByte()
        assertNull(ExperimentalFxInspector.inspect(frame, catalog()))
    }

    private fun syntheticFrame(
        fxA: Int = 200,
        mixChorus: Int = 50,
        fxB: Int = 18,
        reverbTime: Int = 14,
    ): ByteArray {
        val body = ByteArray(1218)
        val packedPrefix = intArrayOf(0x04, 0x01, 0x20, 0x40, 0x11, 0x5C, 0x62)
        var accumulator = 0
        var bits = 0
        var cursor = 0
        for (value in packedPrefix) {
            accumulator = (accumulator shl 7) or value
            bits += 7
            if (bits >= 8) {
                bits -= 8
                body[cursor++] = ((accumulator shr bits) and 0xFF).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        body[cursor] = (accumulator shl 7).toByte()
        body[44] = (fxA shr 8).toByte()
        body[45] = fxA.toByte()
        body[49] = fxB.toByte()
        body[55] = 2
        body[56] = mixChorus.toByte()
        body[60] = reverbTime.toByte()
        val encoded = encodeSevenBit(body)

        val frame = ByteArray(1419)
        byteArrayOf(0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A).copyInto(frame)
        frame[10] = 9
        frame[11] = 66
        "Solar Lead".toByteArray(Charsets.US_ASCII).copyInto(frame, 13)
        frame[23] = 0
        byteArrayOf(1, 0x04, 0x01, 0x20, 0x40, 0x11, 0x5C, 0x62).copyInto(frame, 24)
        encoded.copyInto(frame, 25)
        frame[1417] = (encoded.sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        frame[1418] = 0xF7.toByte()
        return frame
    }

    private fun encodeSevenBit(body: ByteArray): ByteArray {
        val encoded = ArrayList<Byte>((body.size * 8 + 6) / 7)
        var accumulator = 0
        var bits = 0
        for (value in body) {
            accumulator = (accumulator shl 8) or (value.toInt() and 0xFF)
            bits += 8
            while (bits >= 7) {
                bits -= 7
                encoded += ((accumulator shr bits) and 0x7F).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        if (bits > 0) encoded += ((accumulator shl (7 - bits)) and 0x7F).toByte()
        assertEquals((body.size * 8 + 6) / 7, encoded.size)
        return encoded.toByteArray()
    }
}
