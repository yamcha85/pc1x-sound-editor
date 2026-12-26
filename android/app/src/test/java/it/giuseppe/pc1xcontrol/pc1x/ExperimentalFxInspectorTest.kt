package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.junit.Assert.assertArrayEquals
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

    @Test fun firmwareReverbReferenceRequiresCode16AndTheDeclaredSaxChamberContext() {
        fun inspect(frame: ByteArray, evidence: String = catalog()): ExperimentalFxField {
            val report = requireNotNull(ExperimentalFxInspector.inspect(frame, evidence))
            return report.fields.single { it.id == ExperimentalFxInspector.FXB_REVERB_TIME_ID }
        }

        val frame = syntheticFrame(reverbTime = 16)
        val original = frame.copyOf()
        val reverb = inspect(frame)
        assertEquals(16, reverb.raw)
        assertEquals("2.2 s", reverb.firmwareReference)
        assertNull(reverb.referenceLabel)
        assertNull(reverb.contextNote)
        assertArrayEquals(original, frame)

        for (code in listOf(14, 15, 17, 20)) {
            assertNull(inspect(syntheticFrame(reverbTime = code)).firmwareReference)
        }
        assertNull(inspect(syntheticFrame(fxB = 17, reverbTime = 16)).firmwareReference)
        assertNull(inspect(syntheticFrame(name = "Piano & Strings", reverbTime = 16)).firmwareReference)
        for ((key, replacement) in mapOf("1.01" to "2.02", "User 001" to "User 002", "Sax Chamber" to "Other")) {
            assertNull(inspect(frame, catalog().replace(key, replacement)).firmwareReference)
        }
        frame[100] = (frame[100].toInt() xor 1).toByte()
        assertNull(ExperimentalFxInspector.inspect(frame, catalog()))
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

    @Test fun aDifferentRawProgramNameCannotInheritSolarLeadReferences() {
        val report = requireNotNull(ExperimentalFxInspector.inspect(
            syntheticFrame(name = "Piano & Strings"),
            catalog(),
        ))
        assertTrue(report.fields.all { it.referenceLabel == null })
        assertTrue(report.fields.all {
            it.contextNote.orEmpty().contains("requires Program Solar Lead")
        })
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

    @Test fun importedOriginalBytesFeedTheInspectorWithoutMutation() {
        val source = syntheticFrame()
        val before = source.copyOf()
        val imported = ResearchProgramImport.parse(source) as ResearchProgramImport.Result.Success
        val inspectedCopy = imported.session.originalBytesForLocalBackup()
        val report = requireNotNull(ExperimentalFxInspector.inspect(inspectedCopy, catalog()))
        assertEquals("50%", report.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.referenceLabel)
        assertArrayEquals(before, source)
        assertArrayEquals(before, inspectedCopy)
    }

    @Test fun importerAcceptedShortFrameRemainsUnsupportedByFxInspector() {
        val imported = ResearchProgramImport.parse(
            syntheticImportedFrame(ByteArray(522), "Synthetic"),
        ) as ResearchProgramImport.Result.Success
        assertNull(ExperimentalFxInspector.inspect(
            imported.session.originalBytesForLocalBackup(),
            catalog(),
        ))
    }

    @Test fun syntheticMixChorusCandidateRoundTripsAndChangesOnlyTheDeclaredByte() {
        val body = ResearchProgramCodec.parseObservedFrame(
            syntheticFrame(fxA = 200, mixChorus = 50),
        ).decodedBody
        val source = syntheticImportedFrame(body, "Solar Lead", encodeSevenBitBitwise(body))
        val sourceBefore = source.copyOf()
        val parsed = ResearchProgramCodec.parseObservedFrame(source)
        assertEquals("Solar Lead", parsed.decoded.name)

        val roundTrip = reencodeObservedFrame(source, parsed.decodedBody)
        assertArrayEquals(source, roundTrip)

        val candidateBody = parsed.decodedBody.copyOf()
        candidateBody[56] = 0
        val candidate = reencodeObservedFrame(source, candidateBody)
        val candidateParsed = ResearchProgramCodec.parseObservedFrame(candidate)
        assertArrayEquals(candidateBody, candidateParsed.decodedBody)
        assertEquals(listOf(56), parsed.decodedBody.indices.filter {
            parsed.decodedBody[it] != candidateParsed.decodedBody[it]
        })
        assertEquals(listOf(89, 1417), source.indices.filter { source[it] != candidate[it] })
        val report = requireNotNull(ExperimentalFxInspector.inspect(candidate, catalog()))
        assertEquals(0, report.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.raw)
        assertEquals("0%", report.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.referenceLabel)
        assertArrayEquals(sourceBefore, source)

        val unknownBody = parsed.decodedBody.copyOf().apply { this[56] = 25 }
        val unknownReport = requireNotNull(ExperimentalFxInspector.inspect(
            reencodeObservedFrame(source, unknownBody),
            catalog(),
        ))
        assertNull(unknownReport.fields.single { it.id == ExperimentalFxInspector.FXA_CHORUS_ID }.referenceLabel)

        val corrupt = candidate.copyOf().apply {
            this[lastIndex - 1] = (this[lastIndex - 1].toInt() xor 1).toByte()
        }
        assertNull(ExperimentalProgramBodyDecoder.decode(corrupt))
        assertNull(ExperimentalFxInspector.inspect(corrupt, catalog()))
    }

    private fun syntheticFrame(
        fxA: Int = 200,
        mixChorus: Int = 50,
        fxB: Int = 18,
        reverbTime: Int = 14,
        name: String = "Solar Lead",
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
        return syntheticImportedFrame(body, name)
    }

    private fun syntheticImportedFrame(
        body: ByteArray,
        name: String,
        encoded: ByteArray = encodeSevenBit(body),
    ): ByteArray {
        val size = body.size
        val header = byteArrayOf(
            0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A, 0x01, 0x02, 0, 0, 0, 0,
        )
        header[9] = ((size shr 14) and 0x7F).toByte()
        header[10] = ((size shr 7) and 0x7F).toByte()
        header[11] = (size and 0x7F).toByte()
        val checksum = (encoded.sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        return header + name.toByteArray(Charsets.US_ASCII) + byteArrayOf(0, 1) +
            encoded + byteArrayOf(checksum, 0xF7.toByte())
    }

    private fun reencodeObservedFrame(original: ByteArray, body: ByteArray): ByteArray {
        val parsed = ResearchProgramCodec.parseObservedFrame(original)
        require(body.size == parsed.decodedBody.size)
        val encoded = encodeSevenBit(body)
        val checksum = (encoded.sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        return parsed.prefix + encoded + byteArrayOf(checksum, 0xF7.toByte())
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

    private fun encodeSevenBitBitwise(body: ByteArray): ByteArray {
        val encoded = ByteArray((body.size * 8 + 6) / 7)
        for (sourceBit in 0 until body.size * 8) {
            val bit = (body[sourceBit / 8].toInt() ushr (7 - sourceBit % 8)) and 1
            val targetByte = sourceBit / 7
            val targetBit = 6 - sourceBit % 7
            encoded[targetByte] = (encoded[targetByte].toInt() or (bit shl targetBit)).toByte()
        }
        return encoded
    }
}
