package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class SemanticDependencyContractTest {
    private fun fixture() = JSONObject(File("src/main/assets/semantic-dependencies.synthetic.json").readText())

    @Test fun syntheticGraphHasNoWritableNodes() {
        assertEquals(
            JSONObject(File("../../coordination/coordinator-results/C-PC1X-060/semantic-dependencies.synthetic.json").readText()).toString(),
            fixture().toString()
        )
        val graph = SemanticDependencyContract.parse(fixture().toString())
        assertEquals(7, graph.nodes.size)
        assertFalse(graph.editable)
        assertTrue(graph.nodes.all { it.editability != "true" })
    }

    @Test fun rejectsInvalidGraphs() {
        val mutations: List<(JSONObject) -> Unit> = listOf(
            { it.put("schema_version", "other") },
            { it.getJSONObject("target").put("os", "2.02") },
            { it.getJSONObject("policy").put("unknown_editable", true) },
            { it.getJSONArray("nodes").getJSONObject(1).put("parameter_id", it.getJSONArray("nodes").getJSONObject(0).getString("parameter_id")) },
            { it.getJSONArray("nodes").getJSONObject(1).getJSONArray("requires").put("synthetic.missing") },
            { it.getJSONArray("nodes").getJSONObject(0).getJSONArray("requires").put("synthetic.layer.enabled") },
            { it.getJSONArray("nodes").getJSONObject(0).getJSONObject("editable_when").put("state", "true") },
            { it.getJSONArray("nodes").getJSONObject(0).put("scope", "other") },
            { it.getJSONArray("nodes").getJSONObject(0).put("unknown_reason", 5) },
            { it.getJSONArray("nodes").getJSONObject(0).put("value_type", "unknown").put("allowed_values", org.json.JSONArray().put(1)) },
            { it.getJSONArray("scenarios").getJSONObject(0).getJSONArray("affected").remove(0) }
        )
        mutations.forEach { mutate ->
            val value = fixture()
            mutate(value)
            try {
                SemanticDependencyContract.parse(value.toString())
                fail("Invalid graph accepted")
            } catch (_: IllegalArgumentException) { }
        }
    }

    @Test fun validatesTypedSyntheticDomainsWithoutEnablingEditing() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.put("value_type", "integer")
        node.put("allowed_values", org.json.JSONArray().put(2).put(3))
        assertFalse(SemanticDependencyContract.parse(value.toString()).editable)
        node.put("allowed_values", org.json.JSONArray().put(true))
        try {
            SemanticDependencyContract.parse(value.toString())
            fail("Boolean accepted as integer")
        } catch (_: IllegalArgumentException) { }
    }

    @Test fun decimalDomainsRejectNumericallyDuplicateValues() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.put("value_type", "decimal")
        node.put("allowed_values", org.json.JSONArray().put(1).put(1.0))
        try {
            SemanticDependencyContract.parse(value.toString())
            fail("Duplicate numeric values accepted")
        } catch (_: IllegalArgumentException) { }
    }

    @Test fun unknownVisibilityIsShownAndFalseVisibilityIsHidden() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.getJSONObject("visible_when").put("state", "false")
        val graph = SemanticDependencyContract.parse(value.toString())
        assertEquals(6, graph.visibleNodes().size)
        assertTrue(graph.visibleNodes().all { it.visibility == "unknown" })
        assertFalse(graph.editable)
    }
}
