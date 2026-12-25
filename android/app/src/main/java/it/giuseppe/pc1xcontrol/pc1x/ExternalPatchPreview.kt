package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONArray
import org.json.JSONObject
import java.security.MessageDigest

/** Untrusted local data; preview only. Does not grant capabilities or execute edits. */
internal object ExternalPatchPreview {
    data class Change(val id: String, val layer: Int, val expected: String, val proposed: String, val findings: List<String>)
    data class Report(val findings: List<String>, val changes: List<Change>) { val canApply: Boolean get() = false }
    private data class CandidateField(
        val id: String,
        val category: String,
        val relativeOffset: Int,
        val width: Int,
    )
    private data class RawObservation(
        val parameterId: String,
        val layerNumber: Int,
        val bodyOffsets: List<Int>,
        val bytesHex: String,
    )
    class Snapshot private constructor(
        val sha256: String,
        val displayedName: String?,
        val layers: Int,
        private val candidateFields: List<CandidateField>,
        private val rawObservations: List<RawObservation>,
    ) {
        data class CandidateRawReference(
            val layerNumber: Int,
            val bodyOffsets: List<Int>,
            val bytesHex: String,
        )

        /** Raw bytes are returned only as an unbound reference for an exact catalog ID. */
        internal fun candidateRawReferences(parameterId: String): List<CandidateRawReference> {
            if (candidateFields.none { it.id == parameterId }) return emptyList()
            return rawObservations.asSequence()
                .filter { it.parameterId == parameterId }
                .sortedBy { it.layerNumber }
                .map { observation ->
                    CandidateRawReference(
                        layerNumber = observation.layerNumber,
                        bodyOffsets = observation.bodyOffsets.toList(),
                        bytesHex = observation.bytesHex,
                    )
                }
                .toList()
        }

        companion object {
            fun fromFrame(bytes: ByteArray, catalog: ParameterCatalog): Snapshot {
                val session = OfflineEditSession.open(bytes)
                require(session.program.checksumValidated) { "frame checksum is not validated" }
                require(catalog.candidates.size in 1..56) { "unsupported candidate count" }
                require(session.program.layers.size in 1..4) { "unsupported layer count" }
                val fields = catalog.candidates.map { candidate ->
                    require(candidate.relativeOffset in 0..231 && candidate.width in 1..2) {
                        "invalid candidate geometry"
                    }
                    CandidateField(candidate.id, candidate.category, candidate.relativeOffset, candidate.width)
                }
                val observations = session.program.layers.flatMap { layer ->
                    catalog.candidates.map { candidate ->
                        val raw = session.candidateRawBytes(candidate, layer.number)
                            ?: error("candidate coordinates unavailable or inconsistent")
                        require(raw.bytes.size == candidate.width && raw.bodyOffsets.size == candidate.width)
                        RawObservation(
                            parameterId = candidate.id,
                            layerNumber = layer.number,
                            bodyOffsets = raw.bodyOffsets.toList(),
                            bytesHex = raw.bytes.joinToString(" ") { "%02X".format(it) },
                        )
                    }
                }
                require(observations.size <= 224) { "too many candidate observations" }
                val hash = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
                return Snapshot(hash, session.program.name, session.program.layers.size, fields.toList(), observations.toList())
            }
        }

        internal fun rawObservationText(): String = JSONObject().apply {
            put("schema_version", "1.0")
            put("snapshot_kind", "candidate_raw_observations")
            put("instrument", "Kurzweil PC1X internal sound engine")
            put(
                "notice",
                "Read-only raw bytes at unverified candidate coordinates; not semantic parameter values, not an installable Program. Model, OS, Program identity, interpretation, units and domain are UNKNOWN. Export is user-requested; do not share unless intended.",
            )
            put(
                "source_frame",
                JSONObject()
                    .put("sha256", sha256)
                    .put("checksum_status", "validated")
                    .put("layer_count", layers)
                    .put("model", "UNKNOWN")
                    .put("os", "UNKNOWN")
                    .put("program_identity", "UNKNOWN"),
            )
            put("candidate_fields", JSONArray().apply {
                candidateFields.forEach { field ->
                    put(
                        JSONObject()
                            .put("id", field.id)
                            .put("category", field.category)
                            .put("candidate_relative_offset", field.relativeOffset)
                            .put("width_bytes_candidate", field.width)
                            .put("location_status", "candidate")
                            .put("interpretation", "UNKNOWN")
                            .put("units", "UNKNOWN")
                            .put("domain", "UNKNOWN")
                            .put("access", "candidate_read_only"),
                    )
                }
            })
            put("raw_observations", JSONArray().apply {
                rawObservations.forEach { observation ->
                    put(
                        JSONObject()
                            .put("parameter_id", observation.parameterId)
                            .put("layer_number", observation.layerNumber)
                            .put("candidate_body_offsets", JSONArray(observation.bodyOffsets))
                            .put("observed_raw_bytes_hex", observation.bytesHex)
                            .put("observation_kind", "candidate_raw_bytes"),
                    )
                }
            })
        }.toString().also {
            require(it.toByteArray(Charsets.UTF_8).size <= MAX_RAW_SNAPSHOT_BYTES) {
                "raw observation snapshot exceeds the 64 KiB limit"
            }
        }
    }
    private const val MAX_RAW_SNAPSHOT_BYTES = 65536
    private val rootKeys = setOf("schema_version", "instrument", "mode", "source_program", "changes", "author", "notes")
    private val sourceKeys = setOf("os_version", "program_identity", "sha256")
    private val changeKeys = setOf("parameter_id", "layer_index", "expected_current_value", "proposed_value", "reason")
    private fun keys(obj: JSONObject) = obj.keys().asSequence().toSet()
    private fun primitive(v: Any?): Boolean = v is String || v is Boolean || v is Number && v.toDouble().isFinite()
    private fun text(v: Any?) = if (v == null || v == JSONObject.NULL) "UNKNOWN" else v.toString().take(200)
    private fun boundedDepth(input: String): Boolean {
        var depth = 0; var quoted = false; var escape = false
        for (c in input) {
            if (quoted) { if (escape) escape = false else if (c == '\\') escape = true else if (c == '"') quoted = false }
            else when (c) { '"' -> quoted = true; '{', '[' -> { depth++; if (depth > 32) return false }; '}', ']' -> { depth--; if (depth < 0) return false } }
        }
        return depth == 0 && !quoted
    }
    fun inspect(input: String, catalog: ParameterCatalog, snapshot: Snapshot? = null): Report {
        val errors = mutableListOf<String>()
        if (input.length > 65536 || !boundedDepth(input)) return Report(listOf("Invalid JSON size or nesting"), emptyList())
        val root = try { StrictProposalJson.parse(input) } catch (_: Exception) { return Report(listOf("Invalid JSON object"), emptyList()) }
        if (!rootKeys.containsAll(keys(root)) || !keys(root).containsAll(setOf("schema_version", "instrument", "mode", "source_program", "changes"))) errors += "Unexpected or missing root fields"
        if (root.opt("schema_version") != "0.1") {
            return Report(listOf("Wrong schema version"), emptyList())
        }
        if (root.optString("instrument") != "Kurzweil PC1X internal sound engine" || root.optString("mode") != "dry_run") errors += "Wrong schema, instrument or mode"
        for (key in listOf("author", "notes")) if (root.has(key) && root.opt(key) !is String) errors += "Invalid $key"
        val src = root.optJSONObject("source_program")
        if (src == null || keys(src) != sourceKeys || src.opt("os_version") !is String || src.optString("os_version").isBlank() || src.opt("program_identity") !is String || src.optString("program_identity").isBlank() || src.opt("sha256") !is String || !src.optString("sha256").matches(Regex("[0-9a-f]{64}"))) errors += "Invalid source identity or SHA-256"
        if (snapshot == null) errors += "Source identity, OS and snapshot hash cannot be verified locally"
        else {
            errors += if (src?.optString("sha256") == snapshot.sha256) "Snapshot hash matches local frame" else "Source hash differs from local frame"
            errors += "OS and Program identity are not verified by the frame hash"
        }
        val array = root.optJSONArray("changes")
        if (array == null || array.length() > 256) return Report(errors + "Invalid changes array or too many changes", emptyList())
        if (array.length() == 0) errors += "No changes proposed"
        val ids = catalog.candidates.map { it.id }.toSet(); val seen = mutableSetOf<Pair<String, Int>>()
        val changes = (0 until array.length()).map { i ->
            val row = array.optJSONObject(i)
            if (row == null) Change("UNKNOWN", -1, "UNKNOWN", "UNKNOWN", listOf("Invalid change", "Read-only"))
            else {
                val findings = mutableListOf<String>()
                if (!changeKeys.containsAll(keys(row)) || !keys(row).containsAll(setOf("parameter_id", "layer_index", "expected_current_value", "proposed_value"))) findings += "Unexpected or missing fields"
                val id = row.opt("parameter_id") as? String ?: ""; val rawLayer = row.opt("layer_index")
                val layer = if (rawLayer is Int) rawLayer else -1
                if (id !in ids) findings += "Unknown parameter"
                if (layer !in 0..3) findings += "Invalid layer"
                else if (snapshot != null && layer >= snapshot.layers) findings += "Layer absent from local snapshot"
                if (!seen.add(id to layer)) findings += "Duplicate parameter and layer"
                val expected = row.opt("expected_current_value"); val proposed = row.opt("proposed_value")
                if (!primitive(expected) || !primitive(proposed)) findings += "Invalid value type"
                else {
                    if ((expected is Number) != (proposed is Number) || (expected is Boolean) != (proposed is Boolean) || (expected is String) != (proposed is String)) findings += "Expected and proposed types differ"
                    else if (expected == proposed) findings += "No change proposed"
                }
                if (row.has("reason") && row.opt("reason") !is String) findings += "Invalid reason"
                findings += "Current value and range UNKNOWN; edit not authorized"
                Change(id.take(200), layer, text(row.opt("expected_current_value")), text(row.opt("proposed_value")), findings)
            }
        }
        return Report(errors, changes)
    }
    fun registryText(catalog: ParameterCatalog, snapshot: Snapshot? = null): String = JSONObject().apply {
        put("schema_version", "0.1"); put("instrument", "Kurzweil PC1X internal sound engine")
        put("notice", "Read-only metadata; no raw bytes or verified parameter values. OS and Program identity unverified.")
        if (snapshot != null) put("local_snapshot", JSONObject().put("sha256", snapshot.sha256).put("layers", snapshot.layers).put("os", "UNKNOWN").put("program_identity", "UNKNOWN"))
        put("parameters", JSONArray().apply { catalog.candidates.forEach { p -> put(JSONObject().put("id", p.id).put("category", p.category).put("access", "candidate_read_only")) } })
    }.toString(2)
}
