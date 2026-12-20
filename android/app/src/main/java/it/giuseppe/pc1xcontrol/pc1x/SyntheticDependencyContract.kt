package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONArray
import org.json.JSONObject

/**
 * Fail-closed validator for the *synthetic* semantic-dependency graph.
 *
 * This is a reusable research component, not a contract for the real parameter
 * catalog. It never maps synthetic IDs to the 56 candidate IDs, exposes no
 * editing capability and produces no UI. Every node is validated as unknown /
 * non-editable; scenarios are only ever `blocked`.
 *
 * The strict grammar (no duplicate keys, extensions, trailing input or deep
 * nesting) is enforced ahead of `org.json` by [StrictProposalJson].
 */
internal object SyntheticDependencyContract {
    data class Node(
        val id: String, val scope: String, val requires: List<String>,
        val visibility: String, val editability: String, val reason: String,
    )

    data class Graph(val nodes: List<Node>) {
        val editable = false
        fun visibleNodes(): List<Node> = nodes.filter { it.visibility != "false" }
    }

    private fun keys(value: JSONObject) = value.keys().asSequence().toSet()
    private fun checkKeys(value: JSONObject, expected: Set<String>) {
        require(keys(value) == expected) { "Unexpected or missing fields" }
    }
    private fun string(value: JSONObject, key: String): String {
        val item = value.get(key)
        require(item is String) { "Expected string: $key" }
        return item
    }
    private fun strings(array: JSONArray): List<String> {
        val values = (0 until array.length()).map { index ->
            require(array.get(index) is String) { "Expected string" }
            array.getString(index)
        }
        require(values.size == values.toSet().size) { "Duplicate reference" }
        return values
    }

    fun parse(input: String): Graph {
        val root = StrictProposalJson.parse(input)
        checkKeys(root, setOf("schema_version", "status", "target", "policy", "nodes", "scenarios"))
        require(root.opt("schema_version") == "pc1x-semantic-dependencies/0.1") { "Unsupported contract version" }
        require(root.opt("status") == "synthetic_examples_only") { "Unsupported contract scope" }
        val target = root.getJSONObject("target")
        checkKeys(target, setOf("instrument", "os", "identity_verified"))
        require(target.opt("instrument") == "Kurzweil PC1X" && target.opt("os") == "1.01" &&
            target.opt("identity_verified") == false) { "Unverified target or OS mismatch" }
        val policy = root.getJSONObject("policy")
        checkKeys(policy, setOf("unknown_visible", "unknown_editable", "automatic_promotion", "editable_requires"))
        require(policy.opt("unknown_visible") == true && policy.opt("unknown_editable") == false &&
            policy.opt("automatic_promotion") == false) { "Unsafe policy" }
        require(strings(policy.getJSONArray("editable_requires")) == listOf(
            "pc1x_os101_write_evidence", "typed_bounds_verified", "dependency_resolution_true", "separate_device_consent"
        )) { "Invalid evidence requirements" }
        val rawNodes = root.getJSONArray("nodes")
        require(rawNodes.length() in 1..256) { "Invalid node count" }
        val nodes = (0 until rawNodes.length()).map { index ->
            val node = rawNodes.getJSONObject(index)
            checkKeys(node, setOf("parameter_id", "scope", "requires", "visible_when", "editable_when",
                "value_type", "allowed_values", "unknown_reason", "evidence_refs"))
            val id = string(node, "parameter_id")
            require(id.matches(Regex("^synthetic\\.[a-z][a-z0-9_.]*$"))) { "Unsupported parameter ID" }
            val scope = string(node, "scope")
            require(scope in setOf("program", "layer")) { "Invalid scope" }
            val refs = strings(node.getJSONArray("requires"))
            fun condition(name: String, allowed: Set<String>): String {
                val condition = node.getJSONObject(name)
                checkKeys(condition, setOf("state", "refs"))
                val state = string(condition, "state")
                require(state in allowed && strings(condition.getJSONArray("refs")).all { it in refs }) { "Invalid $name" }
                return state
            }
            val visible = condition("visible_when", setOf("true", "false", "unknown"))
            val editable = condition("editable_when", setOf("false", "unknown"))
            require(refs.isEmpty() || visible == "unknown") { "Unverified dependencies" }
            val type = string(node, "value_type")
            require(type in setOf("unknown", "string", "boolean", "integer", "decimal")) { "Invalid value type" }
            if (type == "unknown") require(node.isNull("allowed_values")) { "Unknown domain must be null" }
            else {
                val values = node.getJSONArray("allowed_values")
                require(values.length() > 0) { "Empty value domain" }
                val seen = mutableSetOf<Pair<String, Any>>()
                for (i in 0 until values.length()) {
                    val value = values.get(i)
                    val valid = when (type) {
                        "string" -> value is String
                        "boolean" -> value is Boolean
                        "integer" -> value is Int || value is Long
                        "decimal" -> value is Number && value.toDouble().isFinite()
                        else -> false
                    }
                    val normalized = if (type == "decimal" && value is Number) value.toDouble() else value
                    require(valid && normalized != null && seen.add(type to normalized)) { "Invalid typed domain" }
                }
            }
            require(node.getJSONArray("evidence_refs").length() == 0) { "Unverified evidence" }
            val reason = string(node, "unknown_reason")
            require(reason.isNotBlank()) { "Missing unknown reason" }
            Node(id, scope, refs, visible, editable, reason)
        }
        val byId = nodes.associateBy { it.id }
        require(byId.size == nodes.size) { "Duplicate parameter ID" }
        require(nodes.all { node -> node.requires.all { it in byId } }) { "Missing dependency" }
        val visiting = mutableSetOf<String>()
        val visited = mutableSetOf<String>()
        fun visit(id: String) {
            if (id in visited) return
            require(visiting.add(id)) { "Cyclic dependency" }
            byId.getValue(id).requires.forEach(::visit)
            visiting.remove(id)
            visited.add(id)
        }
        nodes.forEach { visit(it.id) }
        val scenarios = root.getJSONArray("scenarios")
        require(scenarios.length() in 1..256) { "Invalid scenarios" }
        val scenarioIds = mutableSetOf<String>()
        for (index in 0 until scenarios.length()) {
            val scenario = scenarios.getJSONObject(index)
            checkKeys(scenario, setOf("id", "changed", "affected", "decision"))
            val scenarioId = string(scenario, "id")
            require(scenarioId.matches(Regex("^[a-z][a-z0-9_]*$")) && scenarioIds.add(scenarioId)) { "Invalid scenario ID" }
            val changed = string(scenario, "changed")
            require(changed in byId && scenario.opt("decision") == "blocked") { "Invalid scenario" }
            val affected = mutableSetOf(changed)
            do {
                val size = affected.size
                nodes.filter { node -> node.requires.any { it in affected } }.forEach { affected.add(it.id) }
            } while (affected.size != size)
            require(strings(scenario.getJSONArray("affected")).toSet() == affected) { "Invalid scenario impact" }
        }
        return Graph(nodes)
    }
}
