package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONArray
import org.json.JSONObject

/** Metadata only; the catalog never exposes writes, MIDI, or decoded sound values. */
data class ParameterCandidate(
    val id: String, val label: String, val category: String,
    val relativeOffset: Int, val width: Int, val offsets: List<List<Int>>,
    val evidence: List<String>, val context: String, val samples: String,
    val missingProof: String, val ambiguity: String, val deviceReadbackStatus: String,
    val reportedOs: String, val os202Status: String,
)

data class DocumentaryControl(
    val id: String, val label: String, val contextType: String,
    val bank: Int?, val program: String?, val detail: String,
)

data class ParameterCatalog(val candidates: List<ParameterCandidate>, val controls: List<DocumentaryControl>) {
    fun search(
        query: String,
        category: String,
        evidenceFilter: String = "All",
        osFilter: String = "All",
        accessFilter: String = "Read-only only",
    ): List<ParameterCandidate> = candidates.filter {
        (category == "All" || it.category == category) &&
            (query.isBlank() || "${it.id} ${it.label} ${it.category} ${it.evidence.joinToString()}".contains(query.trim(), ignoreCase = true)) &&
            when (evidenceFilter) {
                "PC2 editor" -> "EDITOR_PC2" in it.evidence
                "PC2 statistics" -> "STAT_PC2" in it.evidence
                "PC1X device evidence tag" -> "DEVICE_PC1X" in it.evidence
                "No isolated PC1X write report" -> !it.deviceReadbackStatus.contains("single-byte echo and rollback REPORTED")
                else -> true
            } &&
            when (osFilter) {
                "PC1X OS 1.01 report context" -> it.reportedOs.contains("1.01")
                "PC1X OS 2.02 untested" -> it.os202Status.contains("untested", ignoreCase = true)
                else -> true
            } &&
            (accessFilter != "Writable only")
    }
    fun genericControls(): List<DocumentaryControl> = controls.filter { it.contextType == "program_dependent" }
    fun factoryControls(bank: Int?, program: String): List<DocumentaryControl> {
        if (bank == null || bank < 0 || !program.matches(Regex("[0-9]{3}"))) return emptyList()
        return controls.filter { it.contextType == "factory" && it.bank == bank && it.program == program }
    }

    companion object {
        fun parse(json: String): ParameterCatalog {
            val root = JSONObject(json)
            val registry = root.getJSONObject("registry")
            val raw = registry.getJSONArray("parameters")
            require(registry.opt("candidate_count") is Int && registry.opt("candidate_count") == raw.length() &&
                registry.opt("writable_count") is Int && registry.opt("writable_count") == 0)
            val candidates = (0 until raw.length()).map { i ->
                val p = raw.getJSONObject(i)
                val access = p.getJSONObject("access")
                require(access.opt("mode") == "candidate_read_only" && access.opt("can_stage_edit") == false &&
                    access.opt("can_export_installable") == false && access.opt("can_transmit") == false)
                require(p.opt("scope") == "layer")
                val constraints = p.getJSONObject("value_constraints")
                for (name in listOf("valid_write_range", "enum_verified_pc1x", "units_verified_pc1x")) {
                    require(constraints.has(name) && constraints.isNull(name)) { "Unsupported verified constraint: $name" }
                }
                val loc = p.getJSONObject("location")
                val ev = p.getJSONObject("evidence")
                val positions = loc.getJSONArray("candidate_offsets_per_layer")
                val offsets = (0 until positions.length()).map { n ->
                    val v = positions.get(n)
                    when (v) {
                        is JSONArray -> (0 until v.length()).map { v.getInt(it) }
                        is Number -> listOf(v.toInt())
                        else -> throw IllegalArgumentException("Invalid projected offsets")
                    }
                }
                val levels = ev.getJSONArray("levels")
                val evidenceContext = ev.getJSONObject("context")
                val pc1xContext = evidenceContext.optJSONObject("pc1x_projection")
                ParameterCandidate(p.getString("id"), p.getString("display_name"), p.getString("category"),
                    loc.getInt("layer_relative_offset_candidate"), loc.getInt("width_bytes_candidate"), offsets,
                    (0 until levels.length()).map { levels.getString(it) }, evidenceContext.toString(2),
                    ev.getJSONArray("pc2_samples_only").toString(2), ev.getString("missing_proof"), ev.getString("ambiguity"),
                    ev.optString("device_readback_status", "Not established"),
                    pc1xContext?.optString("reported_os", "UNKNOWN") ?: "UNKNOWN",
                    pc1xContext?.optString("os_202", "UNKNOWN") ?: "UNKNOWN")
            }
            require(candidates.map { it.id }.distinct().size == candidates.size)
            require(candidates.all { it.offsets.size == 4 && it.width > 0 && it.relativeOffset in 0..231 })
            val docs = root.getJSONArray("documentary_controls")
            val controls = (0 until docs.length()).map { i ->
                val d = docs.getJSONObject(i)
                require(d.opt("editable") == false && d.opt("writeAuthorized") == false &&
                    d.opt("deviceReadVerified") == false && d.has("binaryOffset") && d.isNull("binaryOffset") &&
                    d.has("currentValue") && d.isNull("currentValue"))
                val ctx = d.getJSONObject("context")
                DocumentaryControl(d.getString("id"), d.getString("label"), ctx.getString("type"),
                    if (ctx.has("bank")) ctx.getInt("bank") else null,
                    if (ctx.has("program")) ctx.getString("program") else null, d.toString(2))
            }
            require(controls.map { it.id }.distinct().size == controls.size)
            return ParameterCatalog(candidates, controls)
        }
    }
}
