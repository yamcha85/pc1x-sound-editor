package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONArray
import org.json.JSONObject

/** Validates an untrusted research recipe and reports only a blocked, read-only plan. */
internal object SoundRecipePreview {
    enum class FrameBindingStatus {
        UNBOUND_RECIPE_V01,
        NO_LOCAL_SNAPSHOT,
        FRAME_HASH_MISMATCH,
        LAYER_COUNT_MISMATCH,
        MATCHED_FRAME_BYTES_ONLY,
    }

    enum class RawReferenceStatus {
        NO_LOCAL_SNAPSHOT,
        UNKNOWN_RECIPE_ID,
        NO_CANDIDATE_OBSERVATION,
        UNBOUND_CANDIDATE_ID_ONLY,
        FRAME_HASH_MISMATCH,
        LAYER_COUNT_MISMATCH,
        RECIPE_LAYER_NOT_PRESENT,
        BOUND_CANDIDATE_RAW_LAYER,
        PROGRAM_COMMON_RESEARCH_ONLY,
    }

    data class Parameter(
        val id: String,
        val suppliedValue: String,
        val evidenceStatusClaim: String,
        val catalogStatus: String,
        val catalogIdKnown: Boolean,
        val proofNeeded: String?,
        val layerIndex: Int?,
        val rawReferenceStatus: RawReferenceStatus,
        val localRawReferences: List<ExternalPatchPreview.Snapshot.CandidateRawReference>,
        val programCommonKnown: Boolean = false,
        val programCommonContext: String? = null,
        val programCommonProvenance: String? = null,
    )

    data class Report(
        val errors: List<String>,
        val name: String?,
        val description: String?,
        val osVersionClaim: String?,
        val parameters: List<Parameter>,
        val referenceFrameSha256: String? = null,
        val referenceFrameLayers: Int? = null,
        val schemaVersion: String? = null,
        val sourceProgramSha256: String? = null,
        val sourceProgramLayers: Int? = null,
        val frameBindingStatus: FrameBindingStatus? = null,
    ) {
        val canPreview: Boolean get() = errors.isEmpty()
        val canApply: Boolean get() = false
    }

    private class InvalidRecipe(val userMessage: String) : RuntimeException(userMessage)

    private val rootFields = setOf(
        "schema_version", "target", "name", "description", "installability",
        "resource_dependencies", "parameters", "evidence", "sysex_metadata",
    )
    private val parameterFields = setOf(
        "id", "value", "units", "minimum", "maximum", "evidence_status", "evidence_ref",
    )
    private val evidenceStatuses = setOf("hypothesis", "documented", "observed_on_device")
    private const val MAX_JSON_CHARS = 65536
    private const val MAX_PARAMETERS = 256
    private const val MAX_PREFLIGHT_REPORT_BYTES = 262144

    private fun fail(message: String): Nothing = throw InvalidRecipe(message)
    private fun fields(value: JSONObject): Set<String> = value.keys().asSequence().toSet()
    private data class SourceProgram(val sha256: String, val layers: Int)

    private fun checkFields(
        value: JSONObject,
        allowed: Set<String>,
        required: Set<String>,
        label: String,
    ) {
        val keys = fields(value)
        val extra = keys - allowed
        val missing = required - keys
        if (extra.isNotEmpty() || missing.isNotEmpty()) {
            fail("$label has unexpected or missing fields")
        }
    }

    private fun string(
        value: JSONObject,
        key: String,
        label: String,
        maxLength: Int,
        nonBlank: Boolean = false,
    ): String {
        val raw = value.opt(key)
        if (raw !is String || raw.length > maxLength || (nonBlank && raw.isBlank())) {
            fail("Invalid $label.$key")
        }
        return raw
    }

    private fun strings(value: JSONArray, label: String, maxItems: Int = 256): List<String> {
        if (value.length() > maxItems) fail("Too many entries in $label")
        return (0 until value.length()).map { index ->
            val item = value.opt(index)
            if (item !is String || item.length > 1000) fail("Invalid $label entry")
            item
        }
    }

    private fun finiteNumber(value: Any?, label: String): Number {
        if (value !is Number || !value.toDouble().isFinite()) fail("Invalid numeric $label")
        return value
    }

    private fun parseMetadata(value: JSONObject) {
        val allowed = setOf(
            "sha256", "object_type", "object_id", "checksum_verified",
            "roundtrip_verified", "device_import_verified",
        )
        checkFields(value, allowed, emptySet(), "sysex_metadata")
        if (value.has("sha256")) {
            val hash = string(value, "sha256", "sysex_metadata", 64)
            if (!hash.matches(Regex("[a-f0-9]{64}"))) fail("Invalid sysex_metadata.sha256")
        }
        if (value.has("object_type")) string(value, "object_type", "sysex_metadata", 256)
        if (value.has("object_id")) {
            val id = finiteNumber(value.opt("object_id"), "sysex_metadata.object_id")
            if (id.toDouble() % 1.0 != 0.0) fail("Invalid sysex_metadata.object_id")
        }
        for (key in listOf("checksum_verified", "roundtrip_verified", "device_import_verified")) {
            if (value.has(key) && value.opt(key) !is Boolean) fail("Invalid sysex_metadata.$key")
        }
    }

    private fun parseSourceProgram(value: JSONObject): SourceProgram {
        checkFields(value, setOf("sha256", "layer_count"), setOf("sha256", "layer_count"), "source_program")
        val hash = string(value, "sha256", "source_program", 64)
        if (!hash.matches(Regex("[a-f0-9]{64}"))) fail("Invalid source_program.sha256")
        val count = finiteNumber(value.opt("layer_count"), "source_program.layer_count").toDouble()
        if (count % 1.0 != 0.0 || count !in 1.0..4.0) fail("Invalid source_program.layer_count")
        return SourceProgram(hash, count.toInt())
    }

    private fun parseParameter(
        value: JSONObject,
        catalogById: Map<String, ParameterCandidate>,
        referenceSnapshot: ExternalPatchPreview.Snapshot?,
        schemaVersion: String,
        sourceProgram: SourceProgram?,
        frameBindingStatus: FrameBindingStatus,
        fxReferences: Map<String, ExperimentalFxInspector.RecipeReference>?,
    ): Parameter {
        val allowedFields = parameterFields + when (schemaVersion) {
            "0.2" -> setOf("layer_index")
            "0.3" -> setOf("scope", "layer_index")
            else -> emptySet()
        }
        val requiredFields = setOf("id", "value", "evidence_status") +
            when (schemaVersion) { "0.2" -> setOf("layer_index"); "0.3" -> setOf("scope"); else -> emptySet() }
        checkFields(
            value,
            allowedFields,
            requiredFields,
            "parameter",
        )
        val id = string(value, "id", "parameter", 256, nonBlank = true)
        val rawValue = value.opt("value")
        val shownValue = when (rawValue) {
            is String -> {
                if (rawValue.length > 512) fail("Parameter value is too long")
                "\"${rawValue.take(200)}\""
            }
            is Boolean -> rawValue.toString()
            is Number -> {
                finiteNumber(rawValue, "parameter.value")
                rawValue.toString()
            }
            else -> fail("Invalid parameter.value")
        }
        val status = string(value, "evidence_status", "parameter", 64)
        if (status !in evidenceStatuses) fail("Invalid parameter.evidence_status")
        if (value.has("units")) string(value, "units", "parameter", 256)
        if (value.has("evidence_ref")) string(value, "evidence_ref", "parameter", 1000)
        val minimum = if (value.has("minimum")) finiteNumber(value.opt("minimum"), "parameter.minimum") else null
        val maximum = if (value.has("maximum")) finiteNumber(value.opt("maximum"), "parameter.maximum") else null
        if (minimum != null && maximum != null && minimum.toDouble() > maximum.toDouble()) {
            fail("parameter.minimum exceeds parameter.maximum")
        }
        val scope = if (schemaVersion == "0.3") string(value, "scope", "parameter", 32) else "layer"
        if (scope !in setOf("layer", "program_common")) fail("Invalid parameter.scope")
        if (schemaVersion == "0.3" && scope == "program_common" && value.has("layer_index")) fail("Program-common parameter must not declare layer_index")
        val layerIndex = if (schemaVersion == "0.2" || (schemaVersion == "0.3" && scope == "layer")) {
            val rawLayerIndex = finiteNumber(value.opt("layer_index"), "parameter.layer_index").toDouble()
            if (rawLayerIndex % 1.0 != 0.0 || rawLayerIndex !in 0.0..3.0) {
                fail("Invalid parameter.layer_index")
            }
            rawLayerIndex.toInt()
        } else {
            null
        }
        val candidate = catalogById[id]
        val fx = if (scope == "program_common") fxReferences?.get(id) else null
        if (schemaVersion == "0.3" && scope == "program_common" && candidate != null) fail("Layer parameter requires layer scope")
        if (schemaVersion == "0.3" && scope == "layer" && fxReferences?.containsKey(id) == true) fail("Program-common parameter requires program_common scope")
        val (rawReferenceStatus, rawReferences) = when {
            fx != null -> RawReferenceStatus.PROGRAM_COMMON_RESEARCH_ONLY to emptyList()
            scope == "program_common" -> RawReferenceStatus.UNKNOWN_RECIPE_ID to emptyList()
            candidate == null -> RawReferenceStatus.UNKNOWN_RECIPE_ID to emptyList()
            schemaVersion == "0.1" && referenceSnapshot == null ->
                RawReferenceStatus.NO_LOCAL_SNAPSHOT to emptyList()
            schemaVersion == "0.1" -> {
                val references = requireNotNull(referenceSnapshot).candidateRawReferences(id)
                if (references.isEmpty()) {
                    RawReferenceStatus.NO_CANDIDATE_OBSERVATION to emptyList()
                } else {
                    RawReferenceStatus.UNBOUND_CANDIDATE_ID_ONLY to references
                }
            }
            layerIndex!! >= requireNotNull(sourceProgram).layers ->
                RawReferenceStatus.RECIPE_LAYER_NOT_PRESENT to emptyList()
            referenceSnapshot == null ->
                RawReferenceStatus.NO_LOCAL_SNAPSHOT to emptyList()
            frameBindingStatus == FrameBindingStatus.FRAME_HASH_MISMATCH ->
                RawReferenceStatus.FRAME_HASH_MISMATCH to emptyList()
            frameBindingStatus == FrameBindingStatus.LAYER_COUNT_MISMATCH ->
                RawReferenceStatus.LAYER_COUNT_MISMATCH to emptyList()
            else -> {
                val layerNumber = layerIndex + 1
                val reference = referenceSnapshot.candidateRawReferences(id)
                    .firstOrNull { it.layerNumber == layerNumber }
                if (reference == null) {
                    RawReferenceStatus.NO_CANDIDATE_OBSERVATION to emptyList()
                } else {
                    RawReferenceStatus.BOUND_CANDIDATE_RAW_LAYER to listOf(reference)
                }
            }
        }
        return Parameter(
            id = id,
            suppliedValue = shownValue,
            evidenceStatusClaim = status,
            catalogStatus = if (fx != null) {
                "Program-common observation · read-only · ${fx.context} · ${fx.provenance}; context unverified"
            } else if (candidate != null) {
                "Catalog ID match only · candidate read-only · semantics and capability UNKNOWN"
            } else {
                "Unknown ID · unmapped and read-only"
            },
            catalogIdKnown = candidate != null,
            proofNeeded = fx?.dependency ?: candidate?.missingProof,
            layerIndex = layerIndex,
            rawReferenceStatus = rawReferenceStatus,
            localRawReferences = rawReferences,
            programCommonKnown = fx != null,
            programCommonContext = fx?.context,
            programCommonProvenance = fx?.provenance,
        )
    }

    fun inspect(
        input: String,
        catalog: ParameterCatalog,
        referenceSnapshot: ExternalPatchPreview.Snapshot? = null,
        fxCatalogJson: String? = null,
    ): Report {
        if (input.length > MAX_JSON_CHARS) {
            return Report(listOf("Recipe exceeds the 64 KiB limit"), null, null, null, emptyList())
        }
        val root = try {
            StrictProposalJson.parse(input, MAX_JSON_CHARS)
        } catch (_: Exception) {
            return Report(listOf("Invalid JSON recipe"), null, null, null, emptyList())
        }
        return try {
            val schemaVersion = root.opt("schema_version") as? String
                ?: fail("Unsupported recipe schema version")
            if (schemaVersion !in setOf("0.1", "0.2", "0.3")) fail("Unsupported recipe schema version")
            val fxReferences = fxCatalogJson?.let(ExperimentalFxInspector::recipeReferences)
            if (schemaVersion == "0.3" && fxReferences == null) fail("FX evidence catalog unavailable or invalid")
            val allowedRootFields = rootFields + if (schemaVersion != "0.1") setOf("source_program") else emptySet()
            val requiredRootFields = setOf(
                "schema_version", "target", "name", "installability", "parameters", "evidence",
            ) + if (schemaVersion != "0.1") setOf("source_program") else emptySet()
            checkFields(
                root,
                allowedRootFields,
                requiredRootFields,
                "recipe",
            )
            val target = root.optJSONObject("target") ?: fail("Invalid recipe.target")
            checkFields(target, setOf("model", "os_version"), setOf("model", "os_version"), "target")
            if (string(target, "model", "target", 128) != "Kurzweil PC1X") {
                fail("Recipe target is not Kurzweil PC1X")
            }
            val osVersion = string(target, "os_version", "target", 128, nonBlank = true)
            val name = string(root, "name", "recipe", 200, nonBlank = true)
            val description = if (root.has("description")) string(root, "description", "recipe", 2000) else null
            if (root.opt("installability") != "research_only") {
                fail("Only installability=research_only is supported; other claims are not previewed")
            }
            if (root.has("resource_dependencies")) {
                val dependencies = root.optJSONArray("resource_dependencies")
                    ?: fail("Invalid recipe.resource_dependencies")
                strings(dependencies, "resource_dependencies")
            }
            val evidence = root.optJSONArray("evidence") ?: fail("Invalid recipe.evidence")
            strings(evidence, "evidence")
            if (root.has("sysex_metadata")) {
                val metadata = root.optJSONObject("sysex_metadata") ?: fail("Invalid recipe.sysex_metadata")
                parseMetadata(metadata)
            }
            val sourceProgram = if (schemaVersion != "0.1") {
                val source = root.optJSONObject("source_program") ?: fail("Invalid recipe.source_program")
                parseSourceProgram(source)
            } else {
                null
            }
            val frameBindingStatus = when {
                schemaVersion == "0.1" -> FrameBindingStatus.UNBOUND_RECIPE_V01
                referenceSnapshot == null -> FrameBindingStatus.NO_LOCAL_SNAPSHOT
                sourceProgram?.sha256 != referenceSnapshot.sha256 -> FrameBindingStatus.FRAME_HASH_MISMATCH
                sourceProgram.layers != referenceSnapshot.layers -> FrameBindingStatus.LAYER_COUNT_MISMATCH
                else -> FrameBindingStatus.MATCHED_FRAME_BYTES_ONLY
            }
            val parametersArray = root.optJSONArray("parameters") ?: fail("Invalid recipe.parameters")
            if (parametersArray.length() > MAX_PARAMETERS) fail("Too many recipe parameters")
            val catalogById = catalog.candidates.associateBy { it.id }
            val parameters = mutableListOf<Parameter>()
            val seenParameters = mutableSetOf<Pair<String, Int?>>()
            for (index in 0 until parametersArray.length()) {
                val row = parametersArray.optJSONObject(index) ?: fail("Invalid parameter entry")
                val parsed = parseParameter(
                    row, catalogById, referenceSnapshot, schemaVersion, sourceProgram, frameBindingStatus, fxReferences,
                )
                if (!seenParameters.add(parsed.id to parsed.layerIndex)) fail("Duplicate parameter ID")
                parameters += parsed
            }
            Report(
                errors = emptyList(),
                name = name,
                description = description,
                osVersionClaim = osVersion,
                parameters = parameters,
                referenceFrameSha256 = referenceSnapshot?.sha256,
                referenceFrameLayers = referenceSnapshot?.layers,
                schemaVersion = schemaVersion,
                sourceProgramSha256 = sourceProgram?.sha256,
                sourceProgramLayers = sourceProgram?.layers,
                frameBindingStatus = frameBindingStatus,
            )
        } catch (error: InvalidRecipe) {
            Report(listOf(error.userMessage), null, null, null, emptyList())
        } catch (_: Exception) {
            Report(listOf("Invalid or unsupported research recipe"), null, null, null, emptyList())
        }
    }

    /** Exports diagnostic states only; never recipe values, raw bytes, offsets, or edit plans. */
    fun preflightReportText(report: Report): String = JSONObject().apply {
        put("schema_version", if (report.schemaVersion == "0.3") "0.2" else "0.1")
        put("report_kind", "sound_recipe_preflight")
        put("status", if (report.canPreview) "research_only_blocked" else "invalid_input")
        put("input_schema_version", report.schemaVersion ?: JSONObject.NULL)
        put("decision", "blocked_read_only")
        put("can_apply", false)
        put("diff_status", "not_performed")
        put("raw_bytes_included", false)
        put(
            "notice",
            "Diagnostic preflight only. No recipe values, raw bytes, offsets, semantic diff, or apply plan are included. Claims and frame binding do not prove Program identity, OS, semantics, domain, or editability.",
        )
        put("errors", JSONArray().apply { report.errors.take(16).forEach { put(it.take(256)) } })
        put("frame_binding", JSONObject().apply {
            put("status", report.frameBindingStatus?.name ?: "NOT_EVALUATED")
            put("source_layer_count_claim", report.sourceProgramLayers ?: JSONObject.NULL)
            put("local_snapshot_layer_count", report.referenceFrameLayers ?: JSONObject.NULL)
            put(
                "scope",
                if (report.frameBindingStatus == FrameBindingStatus.MATCHED_FRAME_BYTES_ONLY) {
                    "byte_identity_only"
                } else {
                    "unverified_or_not_bound"
                },
            )
        })
        put("parameters", JSONArray().apply {
            report.parameters.forEach { parameter ->
                val blockers = mutableListOf(
                    "PARAMETER_SEMANTICS_UNKNOWN",
                    "CURRENT_SEMANTIC_VALUE_UNKNOWN",
                    "EDIT_DOMAIN_UNKNOWN",
                    "WRITE_CAPABILITY_UNVERIFIED",
                    "RAW_REFERENCE_NOT_SEMANTIC_VALUE",
                )
                if (!parameter.catalogIdKnown && !parameter.programCommonKnown) blockers += "ID_NOT_IN_CATALOG"
                if (parameter.programCommonKnown) blockers += "PROGRAM_CONTEXT_UNVERIFIED"
                val row = JSONObject()
                        .put("id", parameter.id)
                        .put("layer_index_claim", parameter.layerIndex ?: JSONObject.NULL)
                        .put(
                            "catalog_mapping",
                            if (parameter.programCommonKnown) "program_common_observed_read_only" else if (parameter.catalogIdKnown) "candidate_read_only" else "unknown_id_unmapped",
                        )
                        .put("evidence_status_claim", parameter.evidenceStatusClaim)
                        .put("raw_reference_status", parameter.rawReferenceStatus.name)
                        .put("raw_reference_layers", JSONArray(parameter.localRawReferences.map { it.layerNumber }))
                        .put("proof_needed", parameter.proofNeeded?.take(512) ?: JSONObject.NULL)
                        .put("decision", "blocked_read_only")
                        .put("blocking_reasons", JSONArray(blockers))
                if (report.schemaVersion == "0.3") {
                    row.put("observation_context", parameter.programCommonContext?.take(512) ?: JSONObject.NULL)
                    row.put("observation_provenance", parameter.programCommonProvenance?.take(512) ?: JSONObject.NULL)
                }
                put(row)
            }
        })
    }.toString(2).also {
        require(it.toByteArray(Charsets.UTF_8).size <= MAX_PREFLIGHT_REPORT_BYTES) {
            "preflight report exceeds the 256 KiB limit"
        }
    }
}
