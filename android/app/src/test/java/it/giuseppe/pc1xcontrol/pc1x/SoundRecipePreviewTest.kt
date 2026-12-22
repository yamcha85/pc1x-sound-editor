package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class SoundRecipePreviewTest {
    private val catalog = ParameterCatalog.parse(File("src/main/assets/parameter_catalog.json").readText())

    private fun recipe(
        installability: String = "research_only",
        parameters: JSONArray = JSONArray().put(
            JSONObject()
                .put("id", catalog.candidates.first().id)
                .put("value", 42)
                .put("evidence_status", "hypothesis"),
        ),
    ) = JSONObject()
        .put("schema_version", "0.1")
        .put("target", JSONObject().put("model", "Kurzweil PC1X").put("os_version", "1.01"))
        .put("name", "Local research recipe")
        .put("description", "A synthetic fixture only")
        .put("installability", installability)
        .put("parameters", parameters)
        .put("evidence", JSONArray().put("synthetic-test-fixture"))

    @Test
    fun validResearchRecipeProducesOnlyBlockedReadOnlyPlan() {
        val unknownId = "not-in-the-catalog"
        val input = recipe(parameters = JSONArray()
            .put(JSONObject().put("id", catalog.candidates.first().id).put("value", 42).put("evidence_status", "hypothesis"))
            .put(JSONObject().put("id", unknownId).put("value", "bright").put("evidence_status", "documented")))

        val report = SoundRecipePreview.inspect(input.toString(), catalog)

        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertEquals("Local research recipe", report.name)
        assertEquals("1.01", report.osVersionClaim)
        assertEquals(2, report.parameters.size)
        assertTrue(report.parameters[0].catalogStatus.contains("candidate read-only"))
        assertTrue(report.parameters[0].catalogStatus.contains("semantics and capability UNKNOWN"))
        assertEquals(catalog.candidates.first().missingProof, report.parameters[0].proofNeeded)
        assertEquals(SoundRecipePreview.RawReferenceStatus.NO_LOCAL_SNAPSHOT, report.parameters[0].rawReferenceStatus)
        assertTrue(report.parameters[0].localRawReferences.isEmpty())
        assertEquals(unknownId, report.parameters[1].id)
        assertTrue(report.parameters[1].catalogStatus.contains("Unknown ID"))
        assertNull(report.parameters[1].proofNeeded)
        assertEquals(SoundRecipePreview.RawReferenceStatus.UNKNOWN_RECIPE_ID, report.parameters[1].rawReferenceStatus)
        assertTrue(report.parameters[1].localRawReferences.isEmpty())
        assertEquals("\"bright\"", report.parameters[1].suppliedValue)
    }

    @Test
    fun selectedSnapshotAddsUnboundRawReferencesByCandidateIdAndLayerOnly() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val original = frame.copyOf()
        val candidate = catalog.candidates.first()
        val unknownId = "not-in-the-catalog"
        val input = recipe(
            parameters = JSONArray()
                .put(JSONObject().put("id", candidate.id).put("value", 999).put("evidence_status", "hypothesis"))
                .put(JSONObject().put("id", unknownId).put("value", "bright").put("evidence_status", "documented")),
        ).also {
            // The recipe's OS claim does not bind or filter the independently selected frame.
            it.getJSONObject("target").put("os_version", "2.02")
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val session = OfflineEditSession.open(frame)

        val report = SoundRecipePreview.inspect(input.toString(), catalog, snapshot)

        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertEquals("2.02", report.osVersionClaim)
        assertEquals(snapshot.sha256, report.referenceFrameSha256)
        assertEquals(4, report.referenceFrameLayers)
        val known = report.parameters[0]
        assertEquals(SoundRecipePreview.RawReferenceStatus.UNBOUND_CANDIDATE_ID_ONLY, known.rawReferenceStatus)
        assertEquals(4, known.localRawReferences.size)
        known.localRawReferences.forEach { reference ->
            val expected = requireNotNull(session.candidateRawBytes(candidate, reference.layerNumber))
            assertEquals(expected.bodyOffsets, reference.bodyOffsets)
            assertEquals(expected.bytes.joinToString(" ") { "%02X".format(it) }, reference.bytesHex)
        }
        assertEquals(unknownId, report.parameters[1].id)
        assertEquals(SoundRecipePreview.RawReferenceStatus.UNKNOWN_RECIPE_ID, report.parameters[1].rawReferenceStatus)
        assertTrue(report.parameters[1].localRawReferences.isEmpty())
        assertArrayEquals(original, frame)
        assertTrue(session.compare().differences.isEmpty())
        assertFalse(session.undo())
    }

    @Test
    fun oneLayerSnapshotProvidesOnlyItsUnboundReference() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val report = SoundRecipePreview.inspect(recipe().toString(), catalog, snapshot)

        assertTrue(report.errors.toString(), report.canPreview)
        assertEquals(1, report.referenceFrameLayers)
        assertEquals(SoundRecipePreview.RawReferenceStatus.UNBOUND_CANDIDATE_ID_ONLY, report.parameters.single().rawReferenceStatus)
        assertEquals(listOf(1), report.parameters.single().localRawReferences.map { it.layerNumber })
        assertFalse(report.canApply)
    }

    @Test
    fun replacingOrClearingSnapshotInvalidatesBothPreviewReports() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val firstSnapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val secondSnapshot = ExternalPatchPreview.Snapshot.fromFrame(frame.copyOf(), catalog)
        val recipeReport = SoundRecipePreview.inspect(recipe().toString(), catalog, firstSnapshot)
        val patchReport = ExternalPatchPreview.Report(emptyList(), emptyList())
        val initial = ExternalProposalState(firstSnapshot, patchReport, recipeReport)

        val replaced = initial.withSnapshot(secondSnapshot)
        assertSame(secondSnapshot, replaced.snapshot)
        assertNull(replaced.patchReport)
        assertNull(replaced.recipeReport)

        val cleared = replaced.withSnapshot(null)
        assertNull(cleared.snapshot)
        assertNull(cleared.patchReport)
        assertNull(cleared.recipeReport)
    }

    @Test
    fun onlyResearchOnlyInstallabilityIsAccepted() {
        for (status in listOf("candidate_unverified", "validated_program_sysex", "device_verified")) {
            val report = SoundRecipePreview.inspect(recipe(installability = status).toString(), catalog)
            assertFalse(report.canPreview)
            assertFalse(report.canApply)
            assertTrue(report.errors.any { it.contains("Only installability=research_only") })
            assertTrue(report.parameters.isEmpty())
        }
    }

    @Test
    fun rejectsWrongSchemaTargetAndUnexpectedFields() {
        val wrongVersion = recipe().put("schema_version", "0.2")
        assertFalse(SoundRecipePreview.inspect(wrongVersion.toString(), catalog).canPreview)

        val wrongTarget = recipe().put("target", JSONObject().put("model", "PC2").put("os_version", "1.01"))
        assertFalse(SoundRecipePreview.inspect(wrongTarget.toString(), catalog).canPreview)

        val extra = recipe().put("raw_bytes", "00")
        assertTrue(SoundRecipePreview.inspect(extra.toString(), catalog).errors.any { it.contains("unexpected or missing") })
    }

    @Test
    fun rejectsMalformedParametersAndDuplicateIds() {
        val missing = JSONObject().put("id", "field").put("value", 3)
        assertFalse(SoundRecipePreview.inspect(
            recipe(parameters = JSONArray().put(missing)).toString(), catalog,
        ).canPreview)

        val nullValue = JSONObject().put("id", "field").put("value", JSONObject.NULL).put("evidence_status", "hypothesis")
        assertFalse(SoundRecipePreview.inspect(
            recipe(parameters = JSONArray().put(nullValue)).toString(), catalog,
        ).canPreview)

        val repeated = JSONObject().put("id", "same").put("value", 1).put("evidence_status", "hypothesis")
        val duplicateIds = recipe(parameters = JSONArray().put(repeated).put(JSONObject(repeated.toString())))
        assertTrue(SoundRecipePreview.inspect(duplicateIds.toString(), catalog).errors.any { it.contains("Duplicate parameter ID") })
    }

    @Test
    fun rejectsDuplicateJsonKeysMalformedJsonAndOversizedInput() {
        val duplicateKey = """{"schema_version":"0.1","schema_version":"0.1"}"""
        assertFalse(SoundRecipePreview.inspect(duplicateKey, catalog).canPreview)
        assertFalse(SoundRecipePreview.inspect("{", catalog).canPreview)
        assertTrue(SoundRecipePreview.inspect(" ".repeat(65537), catalog).errors.single().contains("64 KiB"))
    }

    @Test
    fun validatesButDoesNotTrustOptionalMetadataAndDeclaredRanges() {
        val metadata = JSONObject()
            .put("sha256", "a".repeat(64))
            .put("checksum_verified", true)
            .put("roundtrip_verified", true)
            .put("device_import_verified", true)
        val parameter = JSONObject()
            .put("id", catalog.candidates.first().id)
            .put("value", 12)
            .put("minimum", 0)
            .put("maximum", 100)
            .put("evidence_status", "observed_on_device")
        val report = SoundRecipePreview.inspect(
            recipe().put("sysex_metadata", metadata).put("parameters", JSONArray().put(parameter)).toString(),
            catalog,
        )
        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertTrue(report.parameters.single().catalogStatus.contains("UNKNOWN"))

        parameter.put("minimum", 101)
        assertFalse(SoundRecipePreview.inspect(
            recipe().put("parameters", JSONArray().put(parameter)).toString(), catalog,
        ).canPreview)
    }

    @Test
    fun strictParserRejectsTrailingDataAndDeepNesting() {
        assertFalse(SoundRecipePreview.inspect(recipe().toString() + "{}", catalog).canPreview)
        val nested = """{"schema_version":"0.1","x":${"[".repeat(40)}0${"]".repeat(40)}}"""
        assertFalse(SoundRecipePreview.inspect(nested, catalog).canPreview)
    }
}
