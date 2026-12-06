package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayInputStream
import java.io.File
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class SoundInspectionDecoderTest {
    private fun fixture() = File("src/androidTest/assets/sound-inspection-synthetic.json").readText()
    private fun document() = JSONObject(fixture())
    private fun decode(json: JSONObject) = SoundInspectionDecoder.decode(json.toString().encodeToByteArray())
    private fun rejected(edit: (JSONObject) -> Unit) {
        val json = document().also(edit)
        assertTrue("Unexpectedly accepted a malformed report", runCatching { decode(json) }.isFailure)
    }

    @Test fun acceptsSingleAndComparison() {
        val raw = document()
        val compared = decode(raw)
        assertEquals(4, compared.program.layers.size)
        assertEquals(4, compared.other?.layers?.size)
        assertEquals(23, compared.differences.count { it.status == InspectionStatus.EQUAL })
        val changed = compared.differences.single { it.status == InspectionStatus.DIFFERENT }
        assertEquals(SoundInspectionField.FILTER_COARSE, changed.field)
        assertEquals(254, changed.left.value)
        assertEquals(5, changed.right.value)

        val single = decode(raw.put("comparison", JSONObject.NULL))
        assertNull(single.other)
        assertTrue(single.differences.isEmpty())
    }

    @Test fun rejectsWrongVersionEditingAndCoercedTypes() {
        rejected { it.put("schema_version", "pc1x-sound-inspection/2") }
        rejected { it.put("editing_authorized", true) }
        rejected { it.put("editing_authorized", "false") }
        rejected { it.getJSONObject("program").getJSONArray("layers").getJSONObject(0).put("layer", "1") }
    }

    @Test fun rejectsDuplicateKeysLayersAndDiffRows() {
        val duplicate = fixture().replace("\"editing_authorized\":false,", "\"editing_authorized\":false,\"editing_authorized\":false,")
        assertNotEquals(fixture(), duplicate)
        assertTrue(runCatching { SoundInspectionDecoder.decode(duplicate.encodeToByteArray()) }.isFailure)
        rejected { it.getJSONObject("program").getJSONArray("layers").getJSONObject(1).put("layer", 1) }
        rejected {
            val rows = it.getJSONObject("comparison").getJSONArray("fields")
            rows.put(1, rows.getJSONObject(0))
        }
    }

    @Test fun rejectsInvalidRawAndComparisonThatContradictsProfiles() {
        rejected {
            it.getJSONObject("program").getJSONArray("layers").getJSONObject(0).getJSONObject("fields")
                .getJSONObject(SoundInspectionField.LFO_PHASE.id).getJSONObject("raw").put("value", 256)
        }
        rejected {
            it.getJSONObject("comparison").getJSONArray("fields").getJSONObject(0).put("status", "different")
        }
        rejected {
            it.getJSONObject("comparison").getJSONArray("fields").getJSONObject(0).getJSONObject("left").put("value", 5)
        }
        rejected { it.getJSONObject("comparison").getJSONArray("fields").remove(0) }
    }

    @Test fun unknownContextKeepsAValidRawComparisonAndNoPredictions() {
        val raw = document()
        for (program in listOf(raw.getJSONObject("program"), raw.getJSONObject("comparison").getJSONObject("program"))) {
            program.put("os", "UNKNOWN").put("model", "UNKNOWN")
        }
        val report = decode(raw)
        assertEquals("UNKNOWN", report.program.os)
        assertEquals(23, report.differences.count { it.status == InspectionStatus.EQUAL })
        assertTrue(report.program.layers.all { it.lfo.value == null && it.funSelectors.value == null && it.instruction.value == null })
    }

    @Test fun rejectsReportedPredictionsOutsideTheirContext() {
        rejected {
            val layer = it.getJSONObject("program").getJSONArray("layers").getJSONObject(0)
            layer.getJSONObject("observations").put("fun1_target_instruction",
                JSONObject("""{"status":"known","value":"ADD.W","evidence":["Synthetic"]}"""))
        }
    }

    @Test fun rejectsTruncatedOversizedAndMalformedUtf8() {
        val bytes = fixture().encodeToByteArray()
        assertTrue(runCatching { SoundInspectionDecoder.decode(bytes.copyOf(bytes.size / 2)) }.isFailure)
        val large = ByteArray(SoundInspectionDecoder.MAX_BYTES + 1)
        assertTrue(runCatching { SoundInspectionDecoder.readBounded(ByteArrayInputStream(large)) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(large) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(byteArrayOf(0xC3.toByte(), 0x28)) }.isFailure)
        assertArrayEquals(bytes, SoundInspectionDecoder.readBounded(ByteArrayInputStream(bytes)))
    }

    @Test fun cancellationAndRejectedImportPreserveThePreviousReport() {
        val original = SoundInspectionState().afterSelection(SoundInspectionSelection.Accepted(decode(document())))
        assertSame(original, original.afterSelection(null))
        val failed = original.afterSelection(SoundInspectionSelection.Failed("Malformed input"))
        assertSame(original.report, failed.report)
        assertEquals("Malformed input", failed.error)
        val accepted = failed.afterSelection(SoundInspectionSelection.Accepted(decode(document().put("comparison", JSONObject.NULL))))
        assertNull(accepted.error)
        assertNull(accepted.report?.other)
    }
}
