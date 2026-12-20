package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class ParameterCatalogTest {
    private fun source(): String = File("src/main/assets/parameter_catalog.json").readText(Charsets.UTF_8)

    @Test fun allCandidatesAreSearchableAndHaveFourLayerProjections() {
        val catalog = ParameterCatalog.parse(source())
        assertEquals(56, catalog.candidates.size)
        assertEquals(56, catalog.search("", "All").size)
        assertEquals(56, catalog.candidates.map { it.id }.distinct().size)
        catalog.candidates.forEach { candidate ->
            assertEquals(candidate.id, catalog.search(candidate.id, "All").single().id)
            assertEquals(4, candidate.offsets.size)
            assertEquals(candidate.offsets[0].first() + 232, candidate.offsets[1].first())
        }
        assertTrue(catalog.search("does-not-exist", "All").isEmpty())
        val category = catalog.candidates.first().category
        assertTrue(catalog.search("", category).all { it.category == category })
    }

    @Test fun documentaryGroupsRequireExactFactoryContext() {
        val catalog = ParameterCatalog.parse(source())
        assertEquals(27, catalog.controls.size)
        assertEquals(5, catalog.genericControls().size)
        assertTrue(catalog.factoryControls(null, "080").isEmpty())
        assertTrue(catalog.factoryControls(0, "80").isEmpty())
        assertTrue(catalog.factoryControls(1, "080").isEmpty())
        assertTrue(catalog.factoryControls(0, "080").isNotEmpty())
        assertTrue(catalog.factoryControls(0, "080").all { it.bank == 0 && it.program == "080" })
    }

    @Test fun evidenceOsAndAccessFiltersNeverPromoteCandidates() {
        val catalog = ParameterCatalog.parse(source())
        assertTrue(catalog.search("", "All", evidenceFilter = "PC2 editor").all { "EDITOR_PC2" in it.evidence })
        assertTrue(catalog.search("", "All", osFilter = "PC1X OS 1.01 report context").all { it.reportedOs.contains("1.01") })
        assertTrue(catalog.search("", "All", accessFilter = "Writable only").isEmpty())
        assertTrue(catalog.search("", "All", accessFilter = "Read-only only").all { it.deviceReadbackStatus.isNotBlank() })
        assertTrue(catalog.search("", "All", evidenceFilter = "No isolated PC1X write report")
            .all { !it.deviceReadbackStatus.contains("single-byte echo and rollback REPORTED") })
    }

    @Test fun writableOrFabricatedDocumentaryDataFailsClosed() {
        val root = JSONObject(source())
        root.getJSONObject("registry").getJSONArray("parameters").getJSONObject(0)
            .getJSONObject("access").put("can_stage_edit", true)
        try { ParameterCatalog.parse(root.toString()); fail("writable catalog accepted") }
        catch (_: IllegalArgumentException) { }
        val root2 = JSONObject(source())
        root2.getJSONArray("documentary_controls").getJSONObject(0).put("currentValue", 12)
        try { ParameterCatalog.parse(root2.toString()); fail("fake value accepted") }
        catch (_: IllegalArgumentException) { }
    }

    @Test fun capabilityMetadataRequiresExactJsonTypes() {
        val mutations: List<(JSONObject) -> Unit> = listOf(
            { it.getJSONObject("registry").put("writable_count", "0") },
            { it.getJSONObject("registry").put("candidate_count", "56") },
            { it.getJSONObject("registry").put("writable_count", false) },
            { it.getJSONObject("registry").getJSONArray("parameters").getJSONObject(0).getJSONObject("access").put("can_transmit", "false") },
            { it.getJSONArray("documentary_controls").getJSONObject(0).put("editable", "false") },
            { it.getJSONArray("documentary_controls").getJSONObject(0).remove("currentValue") },
            { it.getJSONObject("registry").getJSONArray("parameters").getJSONObject(0).put("scope", "program") },
            { it.getJSONObject("registry").getJSONArray("parameters").getJSONObject(0).getJSONObject("value_constraints").put("units_verified_pc1x", "Hz") },
            { it.getJSONObject("registry").getJSONArray("parameters").getJSONObject(0).getJSONObject("value_constraints").remove("valid_write_range") }
        )
        mutations.forEach { mutate ->
            val root = JSONObject(source())
            mutate(root)
            try {
                ParameterCatalog.parse(root.toString())
                fail("Invalid capability metadata accepted")
            } catch (_: IllegalArgumentException) { }
        }
    }
}
