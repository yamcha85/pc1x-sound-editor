package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

/**
 * Exercises the reusable synthetic-dependency component in isolation.
 *
 * The fixture lives inside the Android module (test resources) and is loaded
 * from the classpath: no `../../coordination` path and no checkout-layout
 * dependency. It is the byte-identical synthetic example of C-PC1X-060, locked
 * here by the SHA-256 of its LF-normalized content.
 */
class SyntheticDependencyContractTest {
    private fun fixtureText(): String =
        javaClass.classLoader!!.getResourceAsStream("semantic-dependencies.synthetic.json")!!
            .bufferedReader(Charsets.UTF_8).use { it.readText() }

    private fun fixture(): JSONObject = JSONObject(fixtureText())

    @Test fun fixtureMatchesSyntheticProvenance() {
        val normalized = fixtureText().replace("\r\n", "\n")
        val digest = MessageDigest.getInstance("SHA-256")
            .digest(normalized.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it) }
        assertEquals("b722faff3dd8fac5157b6f87ffb4cdd1f12aa7238d7c9eb426d888c0e05232bb", digest)
    }

    @Test fun syntheticGraphHasNoWritableNodes() {
        val graph = SyntheticDependencyContract.parse(fixtureText())
        assertEquals(7, graph.nodes.size)
        assertFalse(graph.editable)
        assertTrue(graph.nodes.all { it.editability != "true" })
        assertEquals(7, graph.visibleNodes().size)
        assertTrue(graph.nodes.all { it.visibility == "unknown" })
        assertTrue(graph.nodes.all { it.id.startsWith("synthetic.") })
    }

    @Test fun rejectsInvalidSyntheticGraphs() {
        val mutations: List<(JSONObject) -> Unit> = listOf(
            { it.put("schema_version", "other") },
            { it.getJSONObject("target").put("os", "2.02") },
            { it.getJSONObject("policy").put("unknown_editable", true) },
            { it.getJSONObject("policy").put("automatic_promotion", true) },
            { it.getJSONObject("policy").getJSONArray("editable_requires").remove(0) },
            { it.getJSONArray("nodes").getJSONObject(1).put("parameter_id", it.getJSONArray("nodes").getJSONObject(0).getString("parameter_id")) },
            { it.getJSONArray("nodes").getJSONObject(1).getJSONArray("requires").put("synthetic.missing") },
            { it.getJSONArray("nodes").getJSONObject(0).getJSONArray("requires").put("synthetic.layer.enabled") },
            { it.getJSONArray("nodes").getJSONObject(0).getJSONObject("editable_when").put("state", "true") },
            { it.getJSONArray("nodes").getJSONObject(0).put("scope", "other") },
            { it.getJSONArray("nodes").getJSONObject(0).put("unknown_reason", 5) },
            { it.getJSONArray("nodes").getJSONObject(0).put("value_type", "unknown").put("allowed_values", org.json.JSONArray().put(1)) },
            { it.getJSONArray("nodes").getJSONObject(0).getJSONArray("evidence_refs").put("e") },
            { it.getJSONArray("scenarios").getJSONObject(0).getJSONArray("affected").remove(0) }
        )
        mutations.forEach { mutate ->
            val value = fixture()
            mutate(value)
            try {
                SyntheticDependencyContract.parse(value.toString())
                fail("Invalid graph accepted")
            } catch (_: IllegalArgumentException) { }
        }
    }

    @Test fun rejectsMalformedOrNonStrictJson() {
        val texts = listOf(
            "{\"a\":1,\"a\":2}",      // duplicate object keys
            fixtureText() + "{}",      // trailing input
            "{\"a\":1e400}"            // non-finite number
        )
        for (text in texts) {
            try {
                SyntheticDependencyContract.parse(text)
                fail("Non-strict JSON accepted")
            } catch (_: IllegalArgumentException) { }
        }
    }

    @Test fun validatesTypedSyntheticDomainsWithoutEnablingEditing() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.put("value_type", "integer")
        node.put("allowed_values", org.json.JSONArray().put(2).put(3))
        assertFalse(SyntheticDependencyContract.parse(value.toString()).editable)
        node.put("allowed_values", org.json.JSONArray().put(true))
        try {
            SyntheticDependencyContract.parse(value.toString())
            fail("Boolean accepted as integer")
        } catch (_: IllegalArgumentException) { }
    }

    @Test fun decimalDomainsRejectNumericallyDuplicateValues() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.put("value_type", "decimal")
        node.put("allowed_values", org.json.JSONArray().put(1).put(1.0))
        try {
            SyntheticDependencyContract.parse(value.toString())
            fail("Duplicate numeric values accepted")
        } catch (_: IllegalArgumentException) { }
    }

    @Test fun unknownVisibilityIsShownAndFalseVisibilityIsHidden() {
        val value = fixture()
        val node = value.getJSONArray("nodes").getJSONObject(0)
        node.getJSONObject("visible_when").put("state", "false")
        val graph = SyntheticDependencyContract.parse(value.toString())
        assertEquals(6, graph.visibleNodes().size)
        assertTrue(graph.visibleNodes().all { it.visibility == "unknown" })
        assertFalse(graph.editable)
    }
}
