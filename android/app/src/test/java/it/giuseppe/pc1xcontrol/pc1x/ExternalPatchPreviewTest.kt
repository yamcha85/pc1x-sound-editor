package it.giuseppe.pc1xcontrol.pc1x
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class ExternalPatchPreviewTest {
    private val catalog = ParameterCatalog.parse(File("src/main/assets/parameter_catalog.json").readText())
    private fun patch() = JSONObject().put("schema_version", "0.1").put("instrument", "Kurzweil PC1X internal sound engine").put("mode", "dry_run")
        .put("source_program", JSONObject().put("os_version", "1.01").put("program_identity", "test").put("sha256", "a".repeat(64)))
        .put("changes", JSONArray().put(JSONObject().put("parameter_id", catalog.candidates.first().id).put("layer_index", 0).put("expected_current_value", 0).put("proposed_value", 1)))
    @Test fun validProposalIsAlwaysBlockedAndHasNoTrustedSnapshot() {
        val result = ExternalPatchPreview.inspect(patch().toString(), catalog)
        assertFalse(result.canApply); assertEquals(1, result.changes.size)
        assertTrue(result.findings.any { it.contains("cannot be verified") })
        assertTrue(result.changes.single().findings.any { it.contains("not authorized") })
    }
    @Test fun syntheticContractExampleAndUnverifiableOsStayReadOnly() {
        val sample = File("src/test/resources/external-patch-synthetic.json").readText()
        val result = ExternalPatchPreview.inspect(sample, catalog)
        assertFalse(result.canApply)
        assertTrue(result.findings.any { it.contains("cannot be verified locally") })
        assertTrue(result.changes.single().findings.any { it.contains("UNKNOWN") })
        assertTrue(result.changes.single().findings.any { it.contains("not authorized") })

        val unsupportedSchema = sample.replace("\"schema_version\": \"0.1\"", "\"schema_version\": \"99.0\"")
        val unsupported = ExternalPatchPreview.inspect(unsupportedSchema, catalog)
        assertFalse(unsupported.canApply)
        assertTrue(unsupported.findings.any { it.contains("Wrong schema") })
    }
    @Test fun rejectsNonStringAndUnsupportedVersionsAtomically() {
        for (value in listOf<Any>(0.1, true, JSONObject.NULL, JSONArray(), JSONObject(), "0.2")) {
            val result = ExternalPatchPreview.inspect(patch().put("schema_version", value).toString(), catalog)
            assertTrue(result.findings.contains("Wrong schema version"))
            assertTrue(result.changes.isEmpty())
            assertFalse(result.canApply)
        }
        val missing = patch().apply { remove("schema_version") }
        assertTrue(ExternalPatchPreview.inspect(missing.toString(), catalog).changes.isEmpty())
        assertEquals(1, ExternalPatchPreview.inspect(patch().toString(), catalog).changes.size)
        val otherOs = patch().apply { getJSONObject("source_program").put("os_version", "2.02") }
        val result = ExternalPatchPreview.inspect(otherOs.toString(), catalog)
        assertTrue(result.findings.any { it.contains("OS") && it.contains("cannot be verified") })
        assertFalse(result.canApply)
    }
    @Test fun rejectsTamperingDuplicatesLayerAndOversizedInput() {
        val p = patch(); val rows = p.getJSONArray("changes"); val r = rows.getJSONObject(0)
        r.put("can_apply", true).put("layer_index", 6); rows.put(JSONObject(r.toString()))
        val result = ExternalPatchPreview.inspect(p.toString(), catalog)
        assertFalse(result.canApply); assertTrue(result.changes[1].findings.any { it.contains("Duplicate") })
        assertTrue(result.changes[0].findings.any { it.contains("Invalid layer") })
        assertTrue(result.changes[0].findings.any { it.contains("Unexpected") })
        assertTrue(ExternalPatchPreview.inspect("[".repeat(2000) + "]".repeat(2000), catalog).findings.any { it.contains("nesting") })
        assertTrue(ExternalPatchPreview.inspect("x".repeat(65537), catalog).findings.isNotEmpty())
        assertFalse(ExternalPatchPreview.inspect("not JSON", catalog).canApply)
    }
    @Test fun copiedRegistryContainsNoProgram() {
        val value = JSONObject(ExternalPatchPreview.registryText(catalog))
        assertEquals(56, value.getJSONArray("parameters").length())
        assertFalse(value.has("source_program"))
    }
    @Test fun unknownParameterWrongSourceAndInvalidValueStayBlocked() {
        val p = patch(); p.getJSONObject("source_program").put("sha256", "not-a-hash").put("os_version", "")
        p.getJSONArray("changes").getJSONObject(0).put("parameter_id", "unknown.field").put("proposed_value", JSONObject())
        val result = ExternalPatchPreview.inspect(p.toString(), catalog)
        assertFalse(result.canApply)
        assertTrue(result.findings.any { it.contains("Invalid source") })
        assertTrue(result.changes.single().findings.any { it.contains("Unknown parameter") })
        assertTrue(result.changes.single().findings.any { it.contains("Invalid value type") })
    }
    @Test fun strictJsonRejectsExtensionsDuplicatesAndTrailingInput() {
        val valid = patch().toString()
        for (invalid in listOf(valid + " garbage", "{'x':1}", "{\"x\":1,\"x\":2}", "{\"x\":01}", "{\"x\":1,}", "{\"x\":1e999}")) {
            assertTrue(ExternalPatchPreview.inspect(invalid, catalog).findings.any { it.contains("Invalid JSON") })
        }
    }
    @Test fun referenceConformanceCasesStayBlocked() {
        val p = patch()
        p.getJSONArray("changes").getJSONObject(0).put("proposed_value", true).put("raw_offset", 227)
        p.put("mode", "apply")
        var result = ExternalPatchPreview.inspect(p.toString(), catalog)
        assertFalse(result.canApply)
        assertTrue(result.findings.any { it.contains("mode") })
        assertTrue(result.changes.single().findings.any { it.contains("Unexpected") })
        assertTrue(result.changes.single().findings.any { it.contains("types differ") })
        p.put("changes", JSONArray())
        result = ExternalPatchPreview.inspect(p.toString(), catalog)
        assertTrue(result.findings.any { it.contains("No changes") })
        assertFalse(result.canApply)
    }
    @Test fun syntheticSnapshotChecksHashAndLayerWithoutClaimingValuesOrOs() {
        val line = File("src/test/resources/research-codec-vectors.tsv").readLines().first { it.startsWith("frame1\t") }
        val hex = line.split('\t').last(); val bytes = hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(bytes, catalog)
        val p = patch(); p.getJSONObject("source_program").put("sha256", snapshot.sha256)
        var result = ExternalPatchPreview.inspect(p.toString(), catalog, snapshot)
        assertTrue(result.findings.any { it.contains("hash matches") }); assertFalse(result.canApply)
        assertTrue(result.findings.any { it.contains("not verified") })
        assertTrue(result.changes.single().findings.any { it.contains("UNKNOWN") })
        p.getJSONObject("source_program").put("sha256", "b".repeat(64))
        p.getJSONArray("changes").getJSONObject(0).put("layer_index", 1)
        result = ExternalPatchPreview.inspect(p.toString(), catalog, snapshot)
        assertTrue(result.findings.any { it.contains("differs") })
        assertTrue(result.changes.single().findings.any { it.contains("absent") })
        bytes[bytes.lastIndex - 1] = (bytes[bytes.lastIndex - 1].toInt() xor 1).toByte()
        try { ExternalPatchPreview.Snapshot.fromFrame(bytes, catalog); fail("corrupt checksum accepted") } catch (_: IllegalArgumentException) { }
    }

    @Test fun filterCoarseNoGoBlocksPlausibleValuesAndPreservesLocalProgram() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame1\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val original = frame.copyOf()
        val session = OfflineEditSession.open(frame)
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val id = "filter_coarse_candidate_unverified"
        assertTrue(catalog.candidates.any { it.id == id })

        for (claimedOs in listOf("1.01", "2.02")) {
            val proposal = patch()
            proposal.getJSONObject("source_program")
                .put("os_version", claimedOs)
                .put("sha256", snapshot.sha256)
                .put("program_identity", snapshot.displayedName ?: "synthetic Program")
            proposal.getJSONArray("changes").getJSONObject(0)
                .put("parameter_id", id)
                .put("expected_current_value", 3)
                .put("proposed_value", 4)
            val result = ExternalPatchPreview.inspect(proposal.toString(), catalog, snapshot)
            assertEquals(listOf("Snapshot hash matches local frame", "OS and Program identity are not verified by the frame hash"), result.findings)
            assertEquals(listOf("Current value and range UNKNOWN; edit not authorized"), result.changes.single().findings)
            assertFalse(result.canApply)
            assertArrayEquals(original, frame)
            assertArrayEquals(original, session.originalBytesForLocalBackup())
            assertArrayEquals(session.originalDigest(), session.draftDigest())
            assertTrue(session.compare().differences.isEmpty())
            assertFalse(session.undo())
        }
    }

    @Test fun explicitRawSnapshotContainsOnlyCandidateObservationsAndDoesNotMutateFrame() {
        val frame = File("src/test/resources/research-codec-vectors.tsv").useLines { lines ->
            lines.first { it.startsWith("frame4\t") }.split('\t').last()
                .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }
        val before = frame.copyOf()
        val body = ResearchProgramCodec.parseObservedFrame(frame).decodedBody
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, catalog)
        val output = snapshot.rawObservationText()
        val root = JSONObject(output)

        assertArrayEquals(before, frame)
        assertTrue(output.toByteArray(Charsets.UTF_8).size <= 65536)
        assertEquals("1.0", root.getString("schema_version"))
        assertEquals("candidate_raw_observations", root.getString("snapshot_kind"))
        assertEquals(4, root.getJSONObject("source_frame").getInt("layer_count"))
        assertEquals("UNKNOWN", root.getJSONObject("source_frame").getString("model"))
        assertEquals("UNKNOWN", root.getJSONObject("source_frame").getString("os"))
        assertEquals("UNKNOWN", root.getJSONObject("source_frame").getString("program_identity"))
        assertEquals(56, root.getJSONArray("candidate_fields").length())
        assertEquals(224, root.getJSONArray("raw_observations").length())
        assertFalse(root.has("current_value"))
        assertFalse(root.has("proposed_value"))
        assertFalse(root.has("raw_frame"))

        val exportedFields = root.getJSONArray("candidate_fields")
        for (i in 0 until exportedFields.length()) {
            val field = exportedFields.getJSONObject(i)
            assertEquals("candidate_read_only", field.getString("access"))
            assertEquals("candidate", field.getString("location_status"))
            assertEquals("UNKNOWN", field.getString("interpretation"))
            assertEquals("UNKNOWN", field.getString("units"))
            assertEquals("UNKNOWN", field.getString("domain"))
            assertFalse(field.has("current_value"))
            assertFalse(field.has("proposed_value"))
        }

        for (candidate in catalog.candidates) {
            val observation = (0 until root.getJSONArray("raw_observations").length())
                .map { root.getJSONArray("raw_observations").getJSONObject(it) }
                .single { it.getString("parameter_id") == candidate.id && it.getInt("layer_number") == 1 }
            val expectedOffsets = (0 until candidate.width).map {
                290 + candidate.relativeOffset + it
            }
            assertEquals(expectedOffsets, observation.getJSONArray("candidate_body_offsets").let { offsets ->
                (0 until offsets.length()).map { offsets.getInt(it) }
            })
            assertEquals(
                expectedOffsets.joinToString(" ") { "%02X".format(body[it].toInt() and 0xff) },
                observation.getString("observed_raw_bytes_hex"),
            )
            assertEquals("candidate_raw_bytes", observation.getString("observation_kind"))
        }

        val metadataOnly = JSONObject(ExternalPatchPreview.registryText(catalog, snapshot))
        assertFalse(metadataOnly.has("raw_observations"))
        assertFalse(metadataOnly.getString("notice").contains("observed raw bytes"))
        frame[frame.lastIndex - 1] = (frame[frame.lastIndex - 1].toInt() xor 1).toByte()
        assertEquals(output, snapshot.rawObservationText())
    }

    @Test fun rawSnapshotOmitsAbsentLayersAndRejectsInconsistentCandidateCoordinates() {
        val line = File("src/test/resources/research-codec-vectors.tsv").readLines().first { it.startsWith("frame1\t") }
        val frame = line.split('\t').last().chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        val root = JSONObject(ExternalPatchPreview.Snapshot.fromFrame(frame, catalog).rawObservationText())
        assertEquals(1, root.getJSONObject("source_frame").getInt("layer_count"))
        assertEquals(56, root.getJSONArray("raw_observations").length())
        assertTrue((0 until root.getJSONArray("raw_observations").length()).all {
            root.getJSONArray("raw_observations").getJSONObject(it).getInt("layer_number") == 1
        })

        val candidate = catalog.candidates.first()
        val inconsistent = catalog.copy(candidates = catalog.candidates.map {
            if (it.id == candidate.id) {
                it.copy(offsets = it.offsets.mapIndexed { index, offsets ->
                    if (index == 0) offsets.map { offset -> offset + 1 } else offsets
                })
            } else it
        })
        try {
            ExternalPatchPreview.Snapshot.fromFrame(frame, inconsistent)
            fail("inconsistent candidate geometry accepted")
        } catch (_: IllegalStateException) {
        }
    }

    @Test fun rawSnapshotSerializationEnforcesThe64KiBLimit() {
        val line = File("src/test/resources/research-codec-vectors.tsv").readLines().first { it.startsWith("frame1\t") }
        val frame = line.split('\t').last().chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        val oversizedCatalog = catalog.copy(candidates = catalog.candidates.map {
            it.copy(category = "x".repeat(1500))
        })
        val snapshot = ExternalPatchPreview.Snapshot.fromFrame(frame, oversizedCatalog)
        try {
            snapshot.rawObservationText()
            fail("oversized raw snapshot was serialized")
        } catch (_: IllegalArgumentException) {
        }
    }
}
