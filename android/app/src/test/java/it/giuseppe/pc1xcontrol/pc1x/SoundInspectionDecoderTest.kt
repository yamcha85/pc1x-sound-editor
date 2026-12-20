package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayInputStream
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class SoundInspectionDecoderTest {
    private fun fixture() = File("src/androidTest/assets/sound-inspection-synthetic.json").readText()
    private fun extendedFixture() = File("src/androidTest/assets/sound-inspection-v2-synthetic.json").readText()
    private fun document() = JSONObject(fixture())
    private fun extendedDocument() = JSONObject(extendedFixture())
    private fun decode(json: JSONObject) = SoundInspectionDecoder.decode(json.toString().encodeToByteArray())
    private fun rejected(json: JSONObject = document(), edit: (JSONObject) -> Unit) {
        edit(json)
        assertTrue("Unexpectedly accepted a malformed report", runCatching { decode(json) }.isFailure)
    }

    private fun layer(json: JSONObject) = json.getJSONObject("program").getJSONArray("layers").getJSONObject(0)
    private fun field(json: JSONObject, field: SoundInspectionField) = layer(json).getJSONObject("fields").getJSONObject(field.id)

    private val os101Format = "pinned_pc1_os101_primary_compact"
    private val os202Format = "pinned_pc1_os202_primary_compact"
    private val form1Format = "observed_form1_expanded_290_232"
    private val os101Hash = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
    private val os202Hash = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"

    private fun setIdentity(program: JSONObject, os: String, format: String, hash: String) {
        program.put("os", os).put("format", format).put("input_sha256", hash)
        val layers = program.getJSONArray("layers")
        for (layerIndex in 0 until layers.length()) {
            val fields = layers.getJSONObject(layerIndex).getJSONObject("fields")
            for (id in fields.keys()) {
                fields.getJSONObject(id).getJSONObject("context").put("os", os).put("format", format)
            }
        }
    }

    private fun os101Document(): JSONObject {
        val json = extendedDocument().put("comparison", JSONObject.NULL)
        val program = json.getJSONObject("program").put("program", "OS 1.01 Synthetic")
        setIdentity(program, "1.01", os101Format, os101Hash)
        val layers = program.getJSONArray("layers")
        for (layerIndex in 0 until layers.length()) {
            val layer = layers.getJSONObject(layerIndex)
            val fields = layer.getJSONObject("fields")
            for (id in fields.keys()) {
                val reference = JSONObject().put("class", "raw").put("source", "Synthetic OS 1.01 raw")
                    .put("scope", "Synthetic raw-only scope")
                fields.getJSONObject(id).put("references", JSONArray().put(reference))
            }
        }
        return json
    }

    @Test fun acceptsSingleAndComparison() {
        val raw = document()
        val compared = decode(raw)
        assertEquals(InspectionVersion.V1, compared.version)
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
        rejected { it.put("schema_version", "pc1x-sound-inspection/3") }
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
        val large = ByteArray(InspectionVersion.V2.maxBytes + 1)
        assertTrue(runCatching { SoundInspectionDecoder.readBounded(ByteArrayInputStream(large)) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(large) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(byteArrayOf(0xC3.toByte(), 0x28)) }.isFailure)
        assertArrayEquals(bytes, SoundInspectionDecoder.readBounded(ByteArrayInputStream(bytes)))
    }

    @Test fun versionBoundariesUseUtf8BytesAndShareBoundedStreaming() {
        for ((version, fixture) in listOf(InspectionVersion.V1 to fixture(), InspectionVersion.V2 to extendedFixture())) {
            val utf8 = fixture.replace("Synthetic", "Sìntetico").encodeToByteArray()
            val atLimit = utf8 + ByteArray(version.maxBytes - utf8.size) { ' '.code.toByte() }
            assertEquals(version, SoundInspectionDecoder.decode(
                SoundInspectionDecoder.readBounded(ByteArrayInputStream(atLimit)),
            ).version)
            val error = runCatching { SoundInspectionDecoder.decode(atLimit + ' '.code.toByte()) }.exceptionOrNull()
            assertTrue(error is SoundInspectionTooLarge)
            assertEquals(version.maxBytes, (error as SoundInspectionTooLarge).limitBytes)
        }
    }

    @Test fun extendedReportKeepsWordsReferencesAndUnknownsDistinct() {
        val report = decode(extendedDocument())
        assertEquals(InspectionVersion.V2, report.version)
        assertEquals(2, report.program.layers.size)
        assertEquals(1, report.other?.layers?.size)
        val layer = report.program.layers.first()
        assertEquals(18, layer.fields.size)
        assertEquals(0x12AB, layer.fields.getValue(SoundInspectionField.KEYMAP_A).value)
        assertEquals(65535, layer.fields.getValue(SoundInspectionField.KEYMAP_B).value)
        assertNull(layer.fields.getValue(SoundInspectionField.FILTER_SOURCE_2).value)
        val referenceTypes = layer.details.getValue(SoundInspectionField.KEYMAP_A).references.map { it.type }
        assertEquals(listOf(InspectionReferenceClass.MODELED_LOOKUP, InspectionReferenceClass.PC2_LABEL), referenceTypes)
        val difference = report.differences.single { it.status == InspectionStatus.DIFFERENT }
        assertEquals(SoundInspectionField.KEYMAP_A, difference.field)
        assertEquals(0xFFEE, difference.right.value)
        assertTrue(report.differences.filter { it.layer == 2 }.all { it.status == InspectionStatus.NOT_COMPARABLE })
    }

    @Test fun extendedReportRejectsMissingFieldsAndWrongNumericWidths() {
        rejected(extendedDocument()) { layer(it).getJSONObject("fields").remove(SoundInspectionField.DSP1.id) }
        rejected(extendedDocument()) { layer(it).getJSONObject("fields").put("unexpected", JSONObject()) }
        rejected(extendedDocument()) { field(it, SoundInspectionField.KEYMAP_A).getJSONObject("raw").put("value", 65536) }
        rejected(extendedDocument()) { field(it, SoundInspectionField.KEYMAP_B).getJSONObject("raw").put("value", -1) }
        rejected(extendedDocument()) { field(it, SoundInspectionField.DSP1).getJSONObject("raw").put("value", 256) }
    }

    @Test fun extendedReportRejectsInconsistentContextEvidenceAndEditingClaims() {
        rejected(extendedDocument()) { field(it, SoundInspectionField.KEYMAP_A).getJSONObject("context").put("layer", 2) }
        rejected(extendedDocument()) { field(it, SoundInspectionField.KEYMAP_A).getJSONObject("context").put("os", "1.01") }
        rejected(extendedDocument()) { field(it, SoundInspectionField.KEYMAP_A).put("evidence_class", "unproven") }
        rejected(extendedDocument()) { field(it, SoundInspectionField.FILTER_SOURCE_2).put("evidence_class", "raw") }
        rejected(extendedDocument()) {
            field(it, SoundInspectionField.DSP1).put("references", field(it, SoundInspectionField.KEYMAP_A).getJSONArray("references"))
        }
        rejected(extendedDocument()) { field(it, SoundInspectionField.DSP1).getJSONObject("editing_domain").put("status", "known") }
        rejected(extendedDocument()) { it.put("editing_authorized", true) }
        rejected(extendedDocument()) {
            val p = it.getJSONObject("program").put("os", "UNKNOWN")
            val layers = p.getJSONArray("layers")
            for (index in 0 until layers.length()) {
                val fields = layers.getJSONObject(index).getJSONObject("fields")
                for (id in fields.keys()) fields.getJSONObject(id).getJSONObject("context").put("os", "UNKNOWN")
            }
        }
    }

    @Test fun extendedReportReconstructsTheRawComparisonAndRejectsSemanticClaims() {
        fun rows(json: JSONObject) = json.getJSONObject("comparison").getJSONArray("fields")
        rejected(extendedDocument()) { rows(it).put(1, rows(it).getJSONObject(0)) }
        rejected(extendedDocument()) { rows(it).getJSONObject(0).put("status", "different") }
        rejected(extendedDocument()) { rows(it).getJSONObject(0).getJSONObject("left").put("evidence", org.json.JSONArray(listOf("Other"))) }
        rejected(extendedDocument()) { rows(it).getJSONObject(0).put("basis", "semantic") }
        rejected(extendedDocument()) { rows(it).getJSONObject(0).getJSONObject("semantic").put("status", "known") }
    }

    @Test fun factoryOs101AcceptsOnlyRawReferencesAndKeepsRuntimeEvidenceUnknown() {
        val report = decode(os101Document())
        assertEquals(InspectionVersion.V2, report.version)
        assertEquals("1.01", report.program.os)
        assertEquals(os101Format, report.program.format)
        assertEquals(2, report.program.layers.size)
        for (layer in report.program.layers) {
            assertEquals(18, layer.fields.size)
            assertNull(layer.lfo.value)
            assertNull(layer.funSelectors.value)
            assertNull(layer.instruction.value)
            val references = layer.details.values.flatMap { it.references }
            assertTrue(references.isNotEmpty())
            assertTrue(references.all { it.type == InspectionReferenceClass.RAW })
        }
    }

    @Test fun factoryOs101RejectsWrongHashAndCoherentlyRelabeledIdentities() {
        rejected(os101Document()) {
            it.getJSONObject("program").put("input_sha256", "0".repeat(64))
        }
        rejected(os101Document()) {
            setIdentity(it.getJSONObject("program"), "2.02", os101Format, os101Hash)
        }
        rejected(os101Document()) {
            setIdentity(it.getJSONObject("program"), "1.01", os202Format, os101Hash)
        }
        rejected(os101Document()) {
            setIdentity(it.getJSONObject("program"), "2.02", os202Format, os101Hash)
        }
        rejected(os101Document()) {
            setIdentity(it.getJSONObject("program"), "1.01", form1Format, os101Hash)
        }
    }

    @Test fun factoryOs202KeepsRegressionAndRequiresTheSameFailClosedIdentity() {
        assertEquals(os202Format, decode(extendedDocument()).program.format)
        rejected(extendedDocument()) {
            it.getJSONObject("program").put("input_sha256", os101Hash)
        }
        rejected(extendedDocument()) {
            setIdentity(it.getJSONObject("program"), "1.01", os202Format, os202Hash)
        }
        rejected(extendedDocument()) {
            setIdentity(it.getJSONObject("program"), "2.02", os101Format, os202Hash)
        }
        rejected(extendedDocument()) {
            setIdentity(it.getJSONObject("program"), "2.02", form1Format, os202Hash)
        }
        rejected(extendedDocument()) {
            it.getJSONObject("comparison").getJSONObject("program").put("input_sha256", os101Hash)
        }
    }

    @Test fun factoryOs101RejectsNonRawReferences() {
        for (referenceClass in listOf("modeled_lookup", "pc2_label")) {
            rejected(os101Document()) {
                field(it, SoundInspectionField.KEYMAP_A).getJSONArray("references")
                    .getJSONObject(0).put("class", referenceClass)
            }
        }
    }

    @Test fun factoryOs101RejectsOtherwiseValidKnownPredictionsAndInstructions() {
        rejected(os101Document()) {
            it.getJSONObject("program").put("program", "Solar Lead")
            field(it, SoundInspectionField.LFO_PHASE).getJSONObject("raw").put("value", 1)
            field(it, SoundInspectionField.LFO_SHAPE).getJSONObject("raw").put("value", 20)
            layer(it).getJSONObject("predictions").put("lfo1_compiler_initial", JSONObject(
                """{"status":"known","value":{"phase_word":16384,"initial_word":32767},"evidence":["Synthetic"]}""",
            ))
        }
        rejected(os101Document()) {
            it.getJSONObject("program").put("program", "Solar Lead")
            layer(it).getJSONObject("predictions").put("fun1_compiler_selectors", JSONObject(
                """{"status":"known","value":{"directory_selector":3,"input_a_word":32,"input_b_word":40},"evidence":["Synthetic"]}""",
            ))
        }
        rejected(os101Document()) {
            it.getJSONObject("program").put("program", "Solar Lead")
            field(it, SoundInspectionField.FUN_FUNCTION).getJSONObject("raw").put("value", 1)
            layer(it).getJSONObject("observations").put("fun1_target_instruction", JSONObject(
                """{"status":"known","value":"ADD.W","evidence":["Synthetic"]}""",
            ))
        }
    }

    @Test fun extendedPredictionsMustAgreeWithTheirDeclaredInputs() {
        val json = extendedDocument().put("comparison", JSONObject.NULL)
        json.getJSONObject("program").put("program", "Solar Lead")
        field(json, SoundInspectionField.LFO_PHASE).getJSONObject("raw").put("value", 1)
        field(json, SoundInspectionField.LFO_SHAPE).getJSONObject("raw").put("value", 20)
        val prediction = JSONObject("""{"status":"known","value":{"phase_word":16384,"initial_word":32767},"evidence":["Synthetic"]}""")
        layer(json).getJSONObject("predictions").put("lfo1_compiler_initial", prediction)
        assertEquals(32767, decode(json).program.layers[0].lfo.value?.initial)
        rejected(json) { prediction.getJSONObject("value").put("initial_word", 32768) }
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
