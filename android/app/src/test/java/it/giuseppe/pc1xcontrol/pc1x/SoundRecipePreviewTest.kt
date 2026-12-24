package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class SoundRecipePreviewTest {
    private val catalog = ParameterCatalog.parse(File("src/main/assets/parameter_catalog.json").readText())
    private val fxCatalog = File("src/main/assets/pc1x-program-common-fx-observed.json").readText()

    @Test
    fun v03RecognizesProgramCommonWithoutAssigningLayerOrEnablingApply() {
        val ids = listOf(ExperimentalFxInspector.FXA_SELECTOR_ID, ExperimentalFxInspector.FXA_CHORUS_ID, ExperimentalFxInspector.FXB_REVERB_TIME_ID)
        val rows = JSONArray()
        ids.forEach { id -> rows.put(JSONObject().put("id", id).put("value", 12345).put("evidence_status", "hypothesis").put("scope", "program_common")) }
        rows.put(JSONObject().put("id", catalog.candidates.first().id).put("value", 2).put("evidence_status", "hypothesis").put("scope", "layer").put("layer_index", 0))
        rows.put(JSONObject().put("id", "unknown-fx").put("value", 2).put("evidence_status", "hypothesis").put("scope", "program_common"))
        val recipe = recipeV02("a".repeat(64), 1, rows).put("schema_version", "0.3")
        val report = SoundRecipePreview.inspect(recipe.toString(), catalog, fxCatalogJson = fxCatalog)
        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertTrue(report.parameters.take(3).all { it.programCommonKnown && it.layerIndex == null && it.localRawReferences.isEmpty() })
        assertTrue(report.parameters.take(3).all { it.catalogStatus.contains("context unverified") && it.proofNeeded != null })
        assertFalse(report.parameters.last().programCommonKnown)
        val json = JSONObject(SoundRecipePreview.preflightReportText(report))
        assertEquals("0.2", json.getString("schema_version"))
        assertEquals("program_common_observed_read_only", json.getJSONArray("parameters").getJSONObject(0).getString("catalog_mapping"))
        assertTrue(json.getJSONArray("parameters").getJSONObject(0).getString("observation_context").contains("Solar Lead"))
        assertTrue(json.getJSONArray("parameters").getJSONObject(0).getString("observation_provenance").contains("PC1X-162"))
        assertFalse(json.toString().contains("12345"))
        assertFalse(json.toString().contains("a".repeat(64)))
        assertFalse(SoundRecipePreview.inspect(recipe.toString(), catalog).canPreview)
        assertFalse(SoundRecipePreview.inspect(recipe.toString(), catalog, fxCatalogJson = "{}").canPreview)
        assertFalse(SoundRecipePreview.inspect(recipe.toString(), catalog, fxCatalogJson = fxCatalog.replace("PC1X-162 declared panel series, 9 November 2026", "")).canPreview)
        val wrongScope = recipeV02("a".repeat(64), 1, JSONArray().put(JSONObject().put("id", ids[0]).put("value", 2).put("evidence_status", "hypothesis").put("scope", "layer").put("layer_index", 0))).put("schema_version", "0.3")
        assertFalse(SoundRecipePreview.inspect(wrongScope.toString(), catalog, fxCatalogJson = fxCatalog).canPreview)
        val wrongLayer = recipeV02("a".repeat(64), 1, JSONArray().put(JSONObject().put("id", ids[0]).put("value", 2).put("evidence_status", "hypothesis").put("scope", "program_common").put("layer_index", 0))).put("schema_version", "0.3")
        assertFalse(SoundRecipePreview.inspect(wrongLayer.toString(), catalog, fxCatalogJson = fxCatalog).canPreview)
    }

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

    private fun recipeV02(
        sourceHash: String,
        layerCount: Int,
        parameters: JSONArray = JSONArray().put(
            JSONObject()
                .put("id", catalog.candidates.first().id)
                .put("value", 42)
                .put("evidence_status", "hypothesis")
                .put("layer_index", 0),
        ),
    ) = JSONObject()
        .put("schema_version", "0.2")
        .put("target", JSONObject().put("model", "Kurzweil PC1X").put("os_version", "1.01"))
        .put("name", "Local research recipe v0.2")
        .put("installability", "research_only")
        .put("source_program", JSONObject().put("sha256", sourceHash).put("layer_count", layerCount))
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
    fun v02SameIdOnDistinctLayersRetainsIndependentReferencesAndRejectsDuplicatePair() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        fun row(layer: Int) = JSONObject().put("id", catalog.candidates.first().id)
            .put("value", 12345).put("evidence_status", "hypothesis").put("layer_index", layer)
        val rows = JSONArray().put(row(0)).put(row(2))
        val report = SoundRecipePreview.inspect(recipeV02(snapshot.sha256, 4, rows).toString(), catalog, snapshot)
        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertEquals(listOf(0, 2), report.parameters.map { it.layerIndex })
        assertEquals(listOf(listOf(1), listOf(3)), report.parameters.map { it.localRawReferences.map { ref -> ref.layerNumber } })
        val exported = JSONObject(SoundRecipePreview.preflightReportText(report))
        val exportedRows = exported.getJSONArray("parameters")
        assertEquals(2, exportedRows.length())
        assertEquals(0, exportedRows.getJSONObject(0).getInt("layer_index_claim"))
        assertEquals(2, exportedRows.getJSONObject(1).getInt("layer_index_claim"))
        assertFalse(exported.toString().contains("12345"))
        assertFalse(exported.toString().contains(snapshot.sha256))
        val mismatch = SoundRecipePreview.inspect(recipeV02("0".repeat(64), 4, rows).toString(), catalog, snapshot)
        assertTrue(mismatch.canPreview)
        assertTrue(mismatch.parameters.all { it.localRawReferences.isEmpty() })
        val duplicate = SoundRecipePreview.inspect(recipeV02(snapshot.sha256, 4, JSONArray().put(row(0)).put(row(0))).toString(), catalog, snapshot)
        assertFalse(duplicate.canPreview)
        assertTrue(duplicate.errors.any { it.contains("Duplicate parameter ID") })
    }

    @Test
    fun v02ExactFrameBindingShowsOnlyTheDeclaredZeroBasedLayer() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val original = frame.copyOf()
        val candidate = catalog.candidates.first()
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val session = OfflineEditSession.open(frame)
        val parameter = JSONObject()
            .put("id", candidate.id)
            .put("value", 42)
            .put("evidence_status", "hypothesis")
            .put("layer_index", 2)

        val report = SoundRecipePreview.inspect(
            recipeV02(snapshot.sha256, 4, JSONArray().put(parameter)).toString(),
            catalog,
            snapshot,
        )

        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        assertEquals(SoundRecipePreview.FrameBindingStatus.MATCHED_FRAME_BYTES_ONLY, report.frameBindingStatus)
        assertEquals(snapshot.sha256, report.sourceProgramSha256)
        assertEquals(4, report.sourceProgramLayers)
        val row = report.parameters.single()
        assertEquals(2, row.layerIndex)
        assertEquals(SoundRecipePreview.RawReferenceStatus.BOUND_CANDIDATE_RAW_LAYER, row.rawReferenceStatus)
        assertEquals(listOf(3), row.localRawReferences.map { it.layerNumber })
        val expected = requireNotNull(session.candidateRawBytes(candidate, 3))
        assertEquals(expected.bodyOffsets, row.localRawReferences.single().bodyOffsets)
        assertEquals(expected.bytes.joinToString(" ") { "%02X".format(it) }, row.localRawReferences.single().bytesHex)
        assertArrayEquals(original, frame)
        assertTrue(session.compare().differences.isEmpty())
        assertFalse(session.undo())
    }

    @Test
    fun v02HashAndLayerCountMismatchNeverAttributeRawBytes() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val mismatchHash = if (snapshot.sha256 == "0".repeat(64)) "1".repeat(64) else "0".repeat(64)

        val hashMismatch = SoundRecipePreview.inspect(
            recipeV02(mismatchHash, 4).toString(), catalog, snapshot,
        )
        assertTrue(hashMismatch.errors.toString(), hashMismatch.canPreview)
        assertEquals(SoundRecipePreview.FrameBindingStatus.FRAME_HASH_MISMATCH, hashMismatch.frameBindingStatus)
        assertEquals(SoundRecipePreview.RawReferenceStatus.FRAME_HASH_MISMATCH, hashMismatch.parameters.single().rawReferenceStatus)
        assertTrue(hashMismatch.parameters.single().localRawReferences.isEmpty())
        assertFalse(hashMismatch.canApply)

        val countMismatch = SoundRecipePreview.inspect(
            recipeV02(snapshot.sha256, 1).toString(), catalog, snapshot,
        )
        assertTrue(countMismatch.errors.toString(), countMismatch.canPreview)
        assertEquals(SoundRecipePreview.FrameBindingStatus.LAYER_COUNT_MISMATCH, countMismatch.frameBindingStatus)
        assertEquals(SoundRecipePreview.RawReferenceStatus.LAYER_COUNT_MISMATCH, countMismatch.parameters.single().rawReferenceStatus)
        assertTrue(countMismatch.parameters.single().localRawReferences.isEmpty())
        assertFalse(countMismatch.canApply)

        val noSnapshot = SoundRecipePreview.inspect(
            recipeV02("a".repeat(64), 4).toString(), catalog,
        )
        assertTrue(noSnapshot.errors.toString(), noSnapshot.canPreview)
        assertEquals(SoundRecipePreview.FrameBindingStatus.NO_LOCAL_SNAPSHOT, noSnapshot.frameBindingStatus)
        assertEquals(SoundRecipePreview.RawReferenceStatus.NO_LOCAL_SNAPSHOT, noSnapshot.parameters.single().rawReferenceStatus)
        assertTrue(noSnapshot.parameters.single().localRawReferences.isEmpty())
    }

    @Test
    fun v02AbsentDeclaredLayerAndUnknownIdHaveNoRawAttribution() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val absentLayer = JSONObject()
            .put("id", catalog.candidates.first().id)
            .put("value", 42)
            .put("evidence_status", "hypothesis")
            .put("layer_index", 1)
        val unknownId = JSONObject()
            .put("id", "not-in-the-catalog")
            .put("value", 42)
            .put("evidence_status", "hypothesis")
            .put("layer_index", 0)

        val report = SoundRecipePreview.inspect(
            recipeV02(
                snapshot.sha256,
                1,
                JSONArray().put(absentLayer).put(unknownId),
            ).toString(),
            catalog,
            snapshot,
        )

        assertTrue(report.errors.toString(), report.canPreview)
        assertEquals(SoundRecipePreview.RawReferenceStatus.RECIPE_LAYER_NOT_PRESENT, report.parameters[0].rawReferenceStatus)
        assertTrue(report.parameters[0].localRawReferences.isEmpty())
        assertEquals(SoundRecipePreview.RawReferenceStatus.UNKNOWN_RECIPE_ID, report.parameters[1].rawReferenceStatus)
        assertTrue(report.parameters[1].localRawReferences.isEmpty())
        assertFalse(report.canApply)
    }

    @Test
    fun v02RequiresDedicatedSourceHashAndStrictLayerFields() {
        val valid = recipeV02("a".repeat(64), 1)
        assertFalse(SoundRecipePreview.inspect(valid.put("schema_version", "0.3").toString(), catalog).canPreview)

        val noSourceHash = recipeV02("a".repeat(64), 1)
            .put("source_program", JSONObject().put("layer_count", 1))
            .put("sysex_metadata", JSONObject().put("sha256", "a".repeat(64)))
        assertFalse(SoundRecipePreview.inspect(noSourceHash.toString(), catalog).canPreview)

        val uppercaseHash = recipeV02("A".repeat(64), 1)
        assertFalse(SoundRecipePreview.inspect(uppercaseHash.toString(), catalog).canPreview)

        val invalidLayerCount = recipeV02("a".repeat(64), 5)
        assertFalse(SoundRecipePreview.inspect(invalidLayerCount.toString(), catalog).canPreview)

        val missingLayerIndex = recipeV02(
            "a".repeat(64), 1,
            JSONArray().put(JSONObject()
                .put("id", catalog.candidates.first().id)
                .put("value", 42)
                .put("evidence_status", "hypothesis")),
        )
        assertFalse(SoundRecipePreview.inspect(missingLayerIndex.toString(), catalog).canPreview)

        val badLayerIndex = recipeV02(
            "a".repeat(64), 1,
            JSONArray().put(JSONObject()
                .put("id", catalog.candidates.first().id)
                .put("value", 42)
                .put("evidence_status", "hypothesis")
                .put("layer_index", 4)),
        )
        assertFalse(SoundRecipePreview.inspect(badLayerIndex.toString(), catalog).canPreview)

        val extraSourceProperty = recipeV02("a".repeat(64), 1)
            .getJSONObject("source_program")
            .put("program_identity", "claimed-name")
        val unexpected = recipeV02("a".repeat(64), 1).put("source_program", extraSourceProperty)
        assertFalse(SoundRecipePreview.inspect(unexpected.toString(), catalog).canPreview)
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

    @Test
    fun preflightExportReportsBindingAndBlockersWithoutRecipeValuesOrRawData() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val original = frame.copyOf()
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val candidate = catalog.candidates.first()
        val secretValue = "PRIVATE_RECIPE_VALUE_938174"
        val known = JSONObject()
            .put("id", candidate.id)
            .put("value", secretValue)
            .put("evidence_status", "observed_on_device")
            .put("layer_index", 2)
        val unknown = JSONObject()
            .put("id", "unmapped-private-id")
            .put("value", 938174)
            .put("evidence_status", "hypothesis")
            .put("layer_index", 0)
        val report = SoundRecipePreview.inspect(
            recipeV02(
                snapshot.sha256,
                4,
                JSONArray().put(known).put(unknown),
            ).toString(),
            catalog,
            snapshot,
        )

        assertTrue(report.errors.toString(), report.canPreview)
        assertFalse(report.canApply)
        val output = SoundRecipePreview.preflightReportText(report)
        val json = JSONObject(output)
        assertEquals(
            setOf(
                "schema_version", "report_kind", "status", "input_schema_version", "decision",
                "can_apply", "diff_status", "raw_bytes_included", "notice", "errors",
                "frame_binding", "parameters",
            ),
            json.keys().asSequence().toSet(),
        )
        assertEquals("research_only_blocked", json.getString("status"))
        assertEquals("0.2", json.getString("input_schema_version"))
        assertEquals(false, json.getBoolean("can_apply"))
        assertEquals("not_performed", json.getString("diff_status"))
        assertEquals(false, json.getBoolean("raw_bytes_included"))
        assertEquals("MATCHED_FRAME_BYTES_ONLY", json.getJSONObject("frame_binding").getString("status"))
        assertEquals("byte_identity_only", json.getJSONObject("frame_binding").getString("scope"))
        assertEquals(
            setOf("status", "source_layer_count_claim", "local_snapshot_layer_count", "scope"),
            json.getJSONObject("frame_binding").keys().asSequence().toSet(),
        )
        val rows = json.getJSONArray("parameters")
        val knownRow = rows.getJSONObject(0)
        assertEquals(
            setOf(
                "id", "layer_index_claim", "catalog_mapping", "evidence_status_claim",
                "raw_reference_status", "raw_reference_layers", "proof_needed", "decision",
                "blocking_reasons",
            ),
            knownRow.keys().asSequence().toSet(),
        )
        assertEquals(candidate.id, knownRow.getString("id"))
        assertEquals("candidate_read_only", knownRow.getString("catalog_mapping"))
        assertEquals("observed_on_device", knownRow.getString("evidence_status_claim"))
        assertEquals("BOUND_CANDIDATE_RAW_LAYER", knownRow.getString("raw_reference_status"))
        assertEquals(3, knownRow.getJSONArray("raw_reference_layers").getInt(0))
        assertEquals("blocked_read_only", knownRow.getString("decision"))
        assertTrue(knownRow.getJSONArray("blocking_reasons").length() > 0)
        val unknownRow = rows.getJSONObject(1)
        assertEquals("unknown_id_unmapped", unknownRow.getString("catalog_mapping"))
        assertTrue(
            (0 until unknownRow.getJSONArray("blocking_reasons").length())
                .any { unknownRow.getJSONArray("blocking_reasons").getString(it) == "ID_NOT_IN_CATALOG" },
        )
        assertFalse(output.contains(secretValue))
        assertFalse(output.contains("938174"))
        assertFalse(output.contains(snapshot.sha256))
        assertFalse(output.contains("bytes_hex"))
        assertFalse(output.contains("body_offsets"))
        assertFalse(output.contains("candidate_body_offsets"))
        assertArrayEquals(original, frame)
    }

    @Test
    fun preflightExportKeepsV01RawReferencesUnboundAndOmitsValues() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val recipe = recipe(parameters = JSONArray().put(
            JSONObject()
                .put("id", catalog.candidates.first().id)
                .put("value", "PRIVATE_V01_VALUE")
                .put("evidence_status", "hypothesis"),
        ))
        val report = SoundRecipePreview.inspect(recipe.toString(), catalog, snapshot)
        val json = JSONObject(SoundRecipePreview.preflightReportText(report))

        assertTrue(report.errors.toString(), report.canPreview)
        assertEquals("0.1", json.getString("input_schema_version"))
        assertEquals("UNBOUND_RECIPE_V01", json.getJSONObject("frame_binding").getString("status"))
        assertEquals(
            "UNBOUND_CANDIDATE_ID_ONLY",
            json.getJSONArray("parameters").getJSONObject(0).getString("raw_reference_status"),
        )
        assertFalse(json.toString().contains("PRIVATE_V01_VALUE"))
        assertFalse(json.toString().contains(snapshot.sha256))
        assertEquals(false, json.getBoolean("can_apply"))
    }

    @Test
    fun preflightExportRepresentsInvalidAndMismatchedInputsAsBlocked() {
        val invalid = SoundRecipePreview.inspect("{", catalog)
        val invalidJson = JSONObject(SoundRecipePreview.preflightReportText(invalid))
        assertEquals(
            setOf(
                "schema_version", "report_kind", "status", "input_schema_version", "decision",
                "can_apply", "diff_status", "raw_bytes_included", "notice", "errors",
                "frame_binding", "parameters",
            ),
            invalidJson.keys().asSequence().toSet(),
        )
        assertEquals("invalid_input", invalidJson.getString("status"))
        assertEquals("NOT_EVALUATED", invalidJson.getJSONObject("frame_binding").getString("status"))
        assertEquals(0, invalidJson.getJSONArray("parameters").length())
        assertTrue(invalidJson.getJSONArray("errors").length() > 0)
        assertEquals(false, invalidJson.getBoolean("can_apply"))

        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val hashMismatch = SoundRecipePreview.inspect(
            recipeV02("a".repeat(64), 1).toString(),
            catalog,
            snapshot,
        )
        val hashJson = JSONObject(SoundRecipePreview.preflightReportText(hashMismatch))
        assertEquals("FRAME_HASH_MISMATCH", hashJson.getJSONObject("frame_binding").getString("status"))
        assertEquals(
            "FRAME_HASH_MISMATCH",
            hashJson.getJSONArray("parameters").getJSONObject(0).getString("raw_reference_status"),
        )
        assertEquals(false, hashJson.getBoolean("can_apply"))

        val countMismatch = SoundRecipePreview.inspect(
            recipeV02(snapshot.sha256, 2).toString(),
            catalog,
            snapshot,
        )
        val countJson = JSONObject(SoundRecipePreview.preflightReportText(countMismatch))
        assertEquals("LAYER_COUNT_MISMATCH", countJson.getJSONObject("frame_binding").getString("status"))
        assertEquals(
            "LAYER_COUNT_MISMATCH",
            countJson.getJSONArray("parameters").getJSONObject(0).getString("raw_reference_status"),
        )
        assertEquals(0, countJson.getJSONArray("parameters").getJSONObject(0).getJSONArray("raw_reference_layers").length())

        val noSnapshot = JSONObject(
            SoundRecipePreview.preflightReportText(SoundRecipePreview.inspect(recipeV02("a".repeat(64), 1).toString(), catalog)),
        )
        assertEquals("NO_LOCAL_SNAPSHOT", noSnapshot.getJSONObject("frame_binding").getString("status"))

        val absentLayer = JSONObject()
            .put("id", catalog.candidates.first().id)
            .put("value", 42)
            .put("evidence_status", "hypothesis")
            .put("layer_index", 1)
        val absentLayerReport = SoundRecipePreview.inspect(
            recipeV02(snapshot.sha256, 1, JSONArray().put(absentLayer)).toString(),
            catalog,
            snapshot,
        )
        val absentLayerJson = JSONObject(SoundRecipePreview.preflightReportText(absentLayerReport))
        assertEquals(
            "RECIPE_LAYER_NOT_PRESENT",
            absentLayerJson.getJSONArray("parameters").getJSONObject(0).getString("raw_reference_status"),
        )
    }
}
