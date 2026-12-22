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
    private val envelopeFields get() = SoundInspectionField.entries.filter { it.isEnvelope }
    private fun decode(json: JSONObject) = SoundInspectionDecoder.decode(json.toString().encodeToByteArray())
    private fun rejected(json: JSONObject = document(), edit: (JSONObject) -> Unit) {
        edit(json)
        assertTrue("Unexpectedly accepted a malformed report", runCatching { decode(json) }.isFailure)
    }

    private fun layer(json: JSONObject) = json.getJSONObject("program").getJSONArray("layers").getJSONObject(0)
    private fun field(json: JSONObject, field: SoundInspectionField) = layer(json).getJSONObject("fields").getJSONObject(field.id)
    private fun difference(json: JSONObject, field: SoundInspectionField) =
        json.getJSONObject("comparison").getJSONArray("fields").let { rows ->
            (0 until rows.length()).map { rows.getJSONObject(it) }.first { it.getString("id") == field.id }
        }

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

    private fun v3Document(source: JSONObject = extendedDocument()): JSONObject {
        val json = source.put("schema_version", "pc1x-sound-inspection/3")
        val programs = buildList {
            add(json.getJSONObject("program"))
            if (!json.isNull("comparison")) add(json.getJSONObject("comparison").getJSONObject("program"))
        }
        for (program in programs) {
            val programSalt = if (program.getString("program").endsWith("B")) 1 else 0
            val layers = program.getJSONArray("layers")
            for (index in 0 until layers.length()) {
                val layer = layers.getJSONObject(index)
                val layerNumber = layer.getInt("layer")
                val fields = layer.getJSONObject("fields")
                val context = fields.getJSONObject(SoundInspectionField.LFO_PHASE.id).getJSONObject("context")
                for (field in envelopeFields) {
                    val tag = field.envelopeTag!!
                    val offset = field.envelopeOffset!!
                    val origin = if (context.getString("format").startsWith("pinned_")) {
                        "bounded compact tag 0x${tag.toString(16).uppercase().padStart(2, '0')} +$offset, 1 byte(s), big-endian"
                    } else {
                        val start = if (tag == 0x20) 70 else 102
                        "observed Form 1 layer +${start + offset}, 1 byte(s), big-endian"
                    }
                    val reference = when {
                        context.getString("os") == "1.01" && tag == 0x20 ->
                            "PC1X-140 / PC1X-163 / PC1X-166" to
                                "Raw tag 0x20 coordinate transferred through byte-identical pinned Primary records; OS 1.01 tag-0x20 dispatch, ENVCTRL semantics and coefficient meaning remain unverified."
                        context.getString("os") == "1.01" ->
                            "PC1X-115 / PC1X-153 / PC1X-163 / PC1X-166" to
                                "Raw tag 0x21 coordinate structurally anchored and transferred through byte-identical pinned Primary records; OS 1.01 timing meaning, runtime behavior and writability remain unverified."
                        tag == 0x20 ->
                            "PC1X-140" to
                                "Tag 0x20 is a bounded 16-byte raw block aligned to the expanded geometry in 11/11 examined layers; OS 1.01 dispatch, ENVCTRL semantics and coefficient meaning are not established."
                        else ->
                            "PC1X-115" to
                                "Tag 0x21 is a bounded 16-byte raw block aligned to expanded and historical layers 8/8; timing meaning, Natural-branch behavior and writability are not established."
                    }
                    val rawValue = (offset + layerNumber + programSalt) and 0xFF
                    fields.put(field.id, JSONObject()
                        .put("label", field.label)
                        .put("raw", JSONObject().put("status", "known").put("value", rawValue)
                            .put("evidence", JSONArray().put("Synthetic raw candidate")))
                        .put("interpretation", JSONObject().put("status", "unknown")
                            .put("reason", "PC1X consumer, musical meaning and units are unverified"))
                        .put("origin", origin)
                        .put("context", JSONObject(context.toString()).put("layer", layerNumber))
                        .put("evidence_class", "raw")
                        .put("references", JSONArray().put(JSONObject().put("class", "raw")
                            .put("source", reference.first).put("scope", reference.second)))
                        .put("editing_domain", JSONObject().put("status", "unknown")
                            .put("reason", "legal PC1X values for editing are not established"))
                        .put("evidence_needed",
                            "Verify this OS/layer's envelope or ENVCTRL consumer, exact field meaning, legal domain and control effect, then a scoped write/readback and byte-identical rollback."))
                }
            }
        }

        if (!json.isNull("comparison")) {
            val comparison = json.getJSONObject("comparison")
            val left = json.getJSONObject("program")
            val right = comparison.getJSONObject("program")
            val leftLayers = left.getJSONArray("layers").let { array ->
                (0 until array.length()).associateBy { array.getJSONObject(it).getInt("layer") }
            }
            val rightLayers = right.getJSONArray("layers").let { array ->
                (0 until array.length()).associateBy { array.getJSONObject(it).getInt("layer") }
            }
            val rows = comparison.getJSONArray("fields")
            for (rowIndex in 0 until rows.length()) {
                val row = rows.getJSONObject(rowIndex)
                val leftRaw = row.getJSONObject("left")
                val rightRaw = row.getJSONObject("right")
                val field = SoundInspectionField.entries.first { it.id == row.getString("id") }
                row.put("reason", when {
                    left.getString("format") != right.getString("format") ||
                        left.getString("model") != right.getString("model") ||
                        left.getString("os") != right.getString("os") ->
                        "different format, model or OS context"
                    leftRaw.getString("status") != "known" || rightRaw.getString("status") != "known" ->
                        "layer or anchored field missing"
                    else -> "raw values in the same layout context"
                })
                row.put("evidence_needed", field.comparisonEvidenceNeeded)
                row.put("semantic", JSONObject().put("status", "unknown")
                    .put("reason", "PC1X musical equivalence is unverified"))
            }
            for (layerNumber in (leftLayers.keys + rightLayers.keys).sorted()) {
                for (field in envelopeFields) {
                    val leftField = leftLayers[layerNumber]?.let {
                        left.getJSONArray("layers").getJSONObject(it).getJSONObject("fields").getJSONObject(field.id)
                    }
                    val rightField = rightLayers[layerNumber]?.let {
                        right.getJSONArray("layers").getJSONObject(it).getJSONObject("fields").getJSONObject(field.id)
                    }
                    val a = leftField?.getJSONObject("raw")
                        ?: JSONObject().put("status", "unknown").put("reason", "layer absent on the left")
                    val b = rightField?.getJSONObject("raw")
                        ?: JSONObject().put("status", "unknown").put("reason", "layer absent on the right")
                    val status = when {
                        leftField == null || rightField == null -> "not_comparable"
                        a.getString("status") != "known" || b.getString("status") != "known" -> "not_comparable"
                        a.getInt("value") == b.getInt("value") -> "equal"
                        else -> "different"
                    }
                    val reason = when {
                        left.getString("format") != right.getString("format") ||
                            left.getString("model") != right.getString("model") ||
                            left.getString("os") != right.getString("os") ->
                            "different format, model or OS context"
                        a.getString("status") != "known" || b.getString("status") != "known" ->
                            "layer or anchored field missing"
                        else -> "raw values in the same layout context"
                    }
                    rows.put(JSONObject().put("layer", layerNumber).put("id", field.id)
                        .put("left", a).put("right", b).put("status", status)
                        .put("reason", reason)
                        .put("evidence_needed", field.comparisonEvidenceNeeded)
                        .put("basis", "raw")
                        .put("semantic", JSONObject().put("status", "unknown")
                            .put("reason", "PC1X musical equivalence is unverified")))
                }
            }
        }
        return json
    }

    private fun v3Os101Document() = v3Document(os101Document())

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
        val large = ByteArray(InspectionVersion.V3.maxBytes + 1)
        assertTrue(runCatching { SoundInspectionDecoder.readBounded(ByteArrayInputStream(large)) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(large) }.exceptionOrNull() is SoundInspectionTooLarge)
        assertTrue(runCatching { SoundInspectionDecoder.decode(byteArrayOf(0xC3.toByte(), 0x28)) }.isFailure)
        assertArrayEquals(bytes, SoundInspectionDecoder.readBounded(ByteArrayInputStream(bytes)))
    }

    @Test fun versionBoundariesUseUtf8BytesAndShareBoundedStreaming() {
        for ((version, fixture) in listOf(
            InspectionVersion.V1 to fixture(),
            InspectionVersion.V2 to extendedFixture(),
            InspectionVersion.V3 to v3Document().toString(),
        )) {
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

    @Test fun v3ReportAddsSeventeenRawOnlyEnvelopeCandidates() {
        val report = decode(v3Document())
        assertEquals(InspectionVersion.V3, report.version)
        assertEquals(35, report.program.layers.first().fields.size)
        assertEquals(17, envelopeFields.size)
        assertEquals(70, report.differences.size)
        for (field in envelopeFields) {
            assertNotNull(report.program.layers.first().fields.getValue(field).value)
            val details = report.program.layers.first().details.getValue(field)
            assertTrue(details.interpretationReason.contains("unverified"))
            assertEquals("legal PC1X values for editing are not established", details.editingDomainReason)
            assertEquals(listOf(InspectionReferenceClass.RAW), details.references.map { it.type })
            assertTrue(details.origin.contains("bounded compact tag"))
        }
        assertEquals(InspectionStatus.NOT_COMPARABLE,
            report.differences.single { it.layer == 2 && it.field == SoundInspectionField.AMPENV_NATURAL }.status)
        assertEquals(InspectionStatus.DIFFERENT,
            report.differences.single { it.layer == 1 && it.field == SoundInspectionField.AMPENV_NATURAL }.status)
    }

    @Test fun v3RejectsEnvelopeSemanticEditingAndCoordinateClaims() {
        rejected(v3Document()) {
            field(it, SoundInspectionField.AMPENV_NATURAL).getJSONObject("interpretation")
                .put("status", "known").put("reason", "Synthetic")
        }
        rejected(v3Document()) {
            field(it, SoundInspectionField.ENV_CONTROL_ATTACK).getJSONObject("editing_domain")
                .put("status", "known").put("reason", "Synthetic")
        }
        rejected(v3Document()) {
            field(it, SoundInspectionField.AMPENV_LOOP_COUNT).getJSONObject("raw").put("value", 256)
        }
        rejected(v3Document()) {
            field(it, SoundInspectionField.AMPENV_NATURAL).put("origin", "semantic ENVCTRL value")
        }
        rejected(v3Document()) {
            field(it, SoundInspectionField.AMPENV_NATURAL).getJSONArray("references")
                .getJSONObject(0).put("class", "modeled_lookup")
        }
        rejected(v3Document()) {
            field(it, SoundInspectionField.AMPENV_NATURAL).getJSONArray("references")
                .getJSONObject(0).put("scope", "Verified runtime behavior")
        }
        rejected(v3Document()) { layer(it).getJSONObject("fields").remove(SoundInspectionField.AMPENV_NATURAL.id) }
        rejected(v3Document()) {
            it.getJSONObject("comparison").getJSONArray("fields").getJSONObject(0)
                .getJSONObject("semantic").put("status", "known")
        }
    }

    @Test fun v3RejectsUntrustedComparisonTextClaims() {
        rejected(v3Document()) {
            difference(it, SoundInspectionField.AMPENV_NATURAL)
                .put("reason", "This byte is an attack time in milliseconds")
        }
        rejected(v3Document()) {
            difference(it, SoundInspectionField.AMPENV_NATURAL)
                .put("evidence_needed", "The milliseconds scale is verified")
        }
        rejected(v3Document()) {
            difference(it, SoundInspectionField.AMPENV_NATURAL)
                .put("evidence_needed", SoundInspectionField.FILTER_COARSE.comparisonEvidenceNeeded)
        }
        rejected(v3Document()) {
            difference(it, SoundInspectionField.AMPENV_NATURAL).getJSONObject("semantic")
                .put("reason", "Musical equivalence is verified in milliseconds")
        }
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
        assertEquals(os101Hash, report.program.inputSha256)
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

    @Test fun factoryOs101V3KeepsTransferredEnvelopeCoordinatesRawOnly() {
        val report = decode(v3Os101Document())
        assertEquals(InspectionVersion.V3, report.version)
        assertEquals(35, report.program.layers.first().fields.size)
        for (field in envelopeFields) {
            val details = report.program.layers.first().details.getValue(field)
            assertEquals(listOf(InspectionReferenceClass.RAW), details.references.map { it.type })
            assertTrue(details.references.single().source.contains("PC1X-163"))
            assertTrue(details.references.single().scope.contains("remain unverified"))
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
