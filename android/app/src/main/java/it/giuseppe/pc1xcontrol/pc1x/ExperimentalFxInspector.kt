package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONObject

data class ExperimentalFxField(
    val id: String,
    val title: String,
    val offset: Int,
    val width: Int,
    val raw: Int,
    val referenceLabel: String?,
    val referenceContext: String,
    val provenance: String,
    val dependency: String?,
    val contextNote: String?,
    val firmwareReference: String? = null,
)

data class ExperimentalFxRawByte(val offset: Int, val raw: Int)

data class ExperimentalFxReport(
    val fields: List<ExperimentalFxField>,
    val additionalRawBytes: List<ExperimentalFxRawByte>,
)

object ExperimentalFxInspector {
    const val FXA_SELECTOR_ID = "fxa_selection_candidate"
    const val FXA_CHORUS_ID = "fxa_basic_chorus_delay_mix_chorus"
    const val FXB_REVERB_TIME_ID = "fxb_sax_chamber_reverb_time"

    private val titles = mapOf(
        FXA_SELECTOR_ID to "FX-A selector raw word candidate",
        FXA_CHORUS_ID to "FX-A Mix Chorus raw byte candidate",
        FXB_REVERB_TIME_ID to "FX-B Reverb Time raw byte candidate",
    )
    private val rawOnlyOffsets = listOf(49, 55, 58, 61, 62, 63)

    internal data class RecipeReference(val context: String, val provenance: String, val dependency: String?)

    internal fun recipeReferences(json: String): Map<String, RecipeReference>? = runCatching {
        requireNotNull(parseCatalog(json)).associate { row ->
            require(listOf(row.program, row.slot, row.effect, row.osReported, row.provenance, row.dependency ?: "").all { it.isNotBlank() })
            row.id to RecipeReference(
                listOf(row.program, row.slot, row.effect, "OS reported ${row.osReported}").joinToString(" · "),
                row.provenance,
                row.dependency,
            )
        }
    }.getOrNull()

    /**
     * Keeps the firmware conversion separate from the observed catalog points.
     * Returns null for unsupported frames or a malformed/unexpected catalog.
     */
    fun inspect(bytes: ByteArray, catalogJson: String): ExperimentalFxReport? {
        val program = ExperimentalProgramInspector.inspect(bytes) ?: return null
        val body = ExperimentalProgramBodyDecoder.decode(bytes) ?: return null
        val observations = parseCatalog(catalogJson) ?: return null
        val byId = observations.associateBy { it.id }
        if (byId.keys != titles.keys) return null

        fun raw(offset: Int, width: Int, endian: String): Int {
            require(offset >= 0 && width in 1..2 && offset + width <= body.size)
            return when {
                width == 1 -> body[offset].toInt() and 0xFF
                endian == "big" -> ((body[offset].toInt() and 0xFF) shl 8) or
                    (body[offset + 1].toInt() and 0xFF)
                endian == "little" -> (body[offset].toInt() and 0xFF) or
                    ((body[offset + 1].toInt() and 0xFF) shl 8)
                else -> throw IllegalArgumentException("Unsupported catalog endianness")
            }
        }

        val selector = byId.getValue(FXA_SELECTOR_ID)
        val selectorRaw = raw(selector.offset, selector.width, selector.endian)
        val fxBSelectorRaw = body[49].toInt() and 0xFF

        val fields = observations.map { observation ->
            val value = raw(observation.offset, observation.width, observation.endian)
            val requiredSelector = observation.effectSelector
            val selectorContextMatches = when (observation.id) {
                FXA_CHORUS_ID -> requiredSelector == selectorRaw
                FXB_REVERB_TIME_ID -> requiredSelector == fxBSelectorRaw
                else -> true
            }
            val programContextMatches = observation.program == program.name
            val contextMatches = programContextMatches && selectorContextMatches
            val contextNote = when {
                contextMatches -> null
                !programContextMatches ->
                    "UNKNOWN — declared context requires Program ${observation.program}; this frame's raw Program name candidate is ${program.name}."
                observation.id == FXA_CHORUS_ID ->
                    "UNKNOWN — declared context requires raw FX-A selector $requiredSelector; this frame's raw candidate word is $selectorRaw."
                observation.id == FXB_REVERB_TIME_ID ->
                    "UNKNOWN — declared context is ${observation.effect}; the associated context does not match this frame."
                else -> null
            }
            ExperimentalFxField(
                id = observation.id,
                title = titles.getValue(observation.id),
                offset = observation.offset,
                width = observation.width,
                raw = value,
                referenceLabel = if (contextMatches) observation.points[value.toString()] else null,
                referenceContext = listOf(
                    observation.program,
                    observation.slot,
                    observation.effect,
                    "OS reported ${observation.osReported}",
                ).joinToString(" · "),
                provenance = observation.provenance,
                dependency = observation.dependency,
                contextNote = contextNote,
                firmwareReference = if (contextMatches) observation.firmwareReference(value) else null,
            )
        }

        return ExperimentalFxReport(
            fields = fields,
            additionalRawBytes = rawOnlyOffsets.map { offset ->
                ExperimentalFxRawByte(offset, body[offset].toInt() and 0xFF)
            },
        )
    }

    private data class CatalogObservation(
        val id: String,
        val offset: Int,
        val width: Int,
        val endian: String,
        val program: String,
        val slot: String,
        val effect: String,
        val osReported: String,
        val provenance: String,
        val dependency: String?,
        val points: Map<String, String>,
    ) {
        val effectSelector: Int?
            get() = Regex("""^FX-[AB] (\d+) """).find(effect)?.groupValues?.get(1)?.toIntOrNull()

        // C-PC1X-109: Sax Chamber formatter 61 maps code 16 to 22 tenths of a second.
        fun firmwareReference(raw: Int): String? {
            if (id != FXB_REVERB_TIME_ID || raw != 16) return null
            if (program != "Solar Lead" || slot != "User 001") return null
            if (effect != "FX-B 18 Sax Chamber" || osReported != "1.01") return null
            return "2.2 s"
        }
    }

    private fun parseCatalog(json: String): List<CatalogObservation>? = runCatching {
        val root = JSONObject(json)
        require(root.getString("schema_version") == "pc1x-program-common-observed/1")
        require(root.getString("scope") == "research_only")
        require(!root.getBoolean("editing_authorized"))
        val rows = root.getJSONArray("observations")
        require(rows.length() == titles.size)
        (0 until rows.length()).map { index ->
            val row = rows.getJSONObject(index)
            val id = row.getString("id")
            require(id in titles)
            val offset = row.getInt("offset")
            val width = row.optInt("width", 1)
            val endian = row.optString("endian", "big")
            require(offset >= 0 && width in 1..2 && offset + width <= 1218 && endian in setOf("big", "little"))
            val pointsJson = row.getJSONObject("points")
            val points = pointsJson.keys().asSequence().associateWith(pointsJson::getString)
            require(points.isNotEmpty())
            CatalogObservation(
                id = id,
                offset = offset,
                width = width,
                endian = endian,
                program = row.getString("program"),
                slot = row.getString("slot"),
                effect = row.getString("effect"),
                osReported = row.getString("os_reported"),
                provenance = row.getString("provenance"),
                dependency = row.optString("dependency").takeIf(String::isNotBlank),
                points = points,
            )
        }.also { parsed ->
            require(parsed.map { it.id }.toSet() == titles.keys)
            val selector = parsed.single { it.id == FXA_SELECTOR_ID }
            val chorus = parsed.single { it.id == FXA_CHORUS_ID }
            val reverb = parsed.single { it.id == FXB_REVERB_TIME_ID }
            require(selector.width == 2 && selector.endian == "big" && selector.offset == 44)
            require(chorus.width == 1 && chorus.offset == 56 && chorus.effectSelector == 200)
            require(reverb.width == 1 && reverb.offset == 60 && reverb.effectSelector == 18)
        }
    }.getOrNull()
}
