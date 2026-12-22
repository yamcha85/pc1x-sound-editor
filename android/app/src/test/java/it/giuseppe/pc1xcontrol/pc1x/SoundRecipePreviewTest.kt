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
        assertEquals(unknownId, report.parameters[1].id)
        assertTrue(report.parameters[1].catalogStatus.contains("Unknown ID"))
        assertNull(report.parameters[1].proofNeeded)
        assertEquals("\"bright\"", report.parameters[1].suppliedValue)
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
