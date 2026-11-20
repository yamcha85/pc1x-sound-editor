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
}
