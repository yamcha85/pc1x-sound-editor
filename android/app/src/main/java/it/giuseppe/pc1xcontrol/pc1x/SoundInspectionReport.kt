package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.nio.ByteBuffer
import org.json.JSONArray
import org.json.JSONObject

internal enum class InspectionVersion(val wire: String, val maxBytes: Int) {
    V1("pc1x-sound-inspection/1", 64 * 1024),
    V2("pc1x-sound-inspection/2", 384 * 1024),
    V3("pc1x-sound-inspection/3", 512 * 1024),
}

internal enum class InspectionSection(val title: String) {
    KEYMAP("Keymap"), DSP("DSP"), FILTER("Candidati filtro"), ENVELOPE("AmpEnv / Env Control"), LFO("LFO1"), FUN("FUN1"),
}

internal enum class SoundInspectionField(
    val id: String,
    val label: String,
    val section: InspectionSection,
    val width: Int = 1,
    val envelopeTag: Int? = null,
    val envelopeOffset: Int? = null,
) {
    LFO_PHASE("lfo1_phase_candidate", "Phase", InspectionSection.LFO),
    LFO_SHAPE("lfo1_shape_candidate", "Shape", InspectionSection.LFO),
    FUN_FUNCTION("fun1_function_candidate", "Function", InspectionSection.FUN),
    FUN_INPUT_A("fun1_input_a_candidate", "Input A", InspectionSection.FUN),
    FUN_INPUT_B("fun1_input_b_candidate", "Input B", InspectionSection.FUN),
    FILTER_COARSE("filter_coarse_candidate_unverified", "Filter Coarse", InspectionSection.FILTER),
    KEYMAP_A("keymap_id_candidate", "Keymap A candidata", InspectionSection.KEYMAP, 2),
    KEYMAP_B("stereo_keymap_selector_b_candidate", "Keymap B candidata", InspectionSection.KEYMAP, 2),
    DSP_ALGORITHM("structure.dsp_algorithm_selector", "Selettore algoritmo DSP", InspectionSection.DSP),
    DSP1("dsp1_function_selector_candidate", "Selettore DSP1 candidato", InspectionSection.DSP),
    DSP2("dsp2_function_selector_candidate", "Selettore DSP2 candidato", InspectionSection.DSP),
    DSP_BYTE_227("dsp1_clipping_related_byte_candidate", "Byte DSP +227 candidato", InspectionSection.DSP),
    FILTER_SOURCE_1("filter_source1_candidate", "Sorgente 1", InspectionSection.FILTER),
    FILTER_SOURCE_1_DEPTH("filter_source1_depth_candidate", "Profondità sorgente 1", InspectionSection.FILTER),
    FILTER_DEPTH_SOURCE("filter_depth_source_selector_candidate", "Sorgente profondità", InspectionSection.FILTER),
    FILTER_MIN_DEPTH("filter_min_depth_candidate", "Profondità minima", InspectionSection.FILTER),
    FILTER_MAX_DEPTH("filter_max_depth_candidate", "Profondità massima", InspectionSection.FILTER),
    FILTER_SOURCE_2("filter_source2_candidate", "Sorgente 2", InspectionSection.FILTER),
    AMPENV_NATURAL("ampenv_natural_flag_candidate", "AmpEnv Natural candidata", InspectionSection.ENVELOPE,
        envelopeTag = 0x20, envelopeOffset = 2),
    ENV_CONTROL_ATTACK("env_control_attack_adjust_candidate", "Env Control Attack Adjust candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x20, envelopeOffset = 3),
    ENV_CONTROL_RELEASE("env_control_release_adjust_candidate", "Env Control Release Adjust candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x20, envelopeOffset = 12),
    AMPENV_LOOP_COUNT("ampenv_loop_selector_and_count_candidate", "AmpEnv Loop/Count candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 1),
    AMPENV_ATTACK_1_LEVEL("ampenv_attack1_level_candidate", "AmpEnv Attack 1 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 2),
    AMPENV_ATTACK_1_TIME("ampenv_attack1_segment_time_candidate", "AmpEnv Attack 1 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 3),
    AMPENV_ATTACK_2_LEVEL("ampenv_attack2_level_candidate", "AmpEnv Attack 2 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 4),
    AMPENV_ATTACK_2_TIME("ampenv_attack2_segment_time_candidate", "AmpEnv Attack 2 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 5),
    AMPENV_ATTACK_3_LEVEL("ampenv_attack3_level_candidate", "AmpEnv Attack 3 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 6),
    AMPENV_ATTACK_3_TIME("ampenv_attack3_segment_time_candidate", "AmpEnv Attack 3 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 7),
    AMPENV_DECAY_3_LEVEL("ampenv_decay3_level_candidate", "AmpEnv Decay 3 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 8),
    AMPENV_DECAY_3_TIME("ampenv_decay3_segment_time_candidate", "AmpEnv Decay 3 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 9),
    AMPENV_RELEASE_1_LEVEL("ampenv_release1_level_candidate", "AmpEnv Release 1 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 10),
    AMPENV_RELEASE_1_TIME("ampenv_release1_segment_time_candidate", "AmpEnv Release 1 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 11),
    AMPENV_RELEASE_2_LEVEL("ampenv_release2_level_candidate", "AmpEnv Release 2 level candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 12),
    AMPENV_RELEASE_2_TIME("ampenv_release2_segment_time_candidate", "AmpEnv Release 2 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 13),
    AMPENV_RELEASE_3_TIME("ampenv_release3_segment_time_candidate", "AmpEnv Release 3 time candidato",
        InspectionSection.ENVELOPE, envelopeTag = 0x21, envelopeOffset = 15),
    ;

    val isModulation: Boolean get() = section == InspectionSection.LFO || section == InspectionSection.FUN
    val isEnvelope: Boolean get() = envelopeTag != null && envelopeOffset != null
    val rawRange: IntRange get() = if (width == 2) 0..65535 else 0..255
    val comparisonEvidenceNeeded: String
        get() = when (section) {
            InspectionSection.LFO ->
                "Verify LFO consumer and control effect in the same layer and OS, then a scoped write/readback and rollback."
            InspectionSection.FUN ->
                "Verify operand and result provenance in this FUN1 instance, then a scoped write/readback and rollback."
            InspectionSection.ENVELOPE ->
                "Verify this OS/layer's envelope or ENVCTRL consumer, exact field meaning, legal domain and control effect, then a scoped write/readback and byte-identical rollback."
            InspectionSection.KEYMAP -> if (this == KEYMAP_A) {
                "Verify this OS and layer's resource consumer, allowed IDs and controlled audible effect, then a scoped write/readback and byte-identical rollback."
            } else {
                "Verify secondary-field activation, same-layout consumer and allowed resource IDs, then a scoped write/readback and byte-identical rollback."
            }
            InspectionSection.DSP -> if (this == DSP_ALGORITHM) {
                "Verify this OS and layer's active DSP routing, legal algorithm/slot combinations and audible effect, then a scoped write/readback and byte-identical rollback."
            } else {
                "Verify the active DSP slot consumer, valid codes and control effect in this algorithm and OS, then a scoped write/readback and byte-identical rollback."
            }
            InspectionSection.FILTER ->
                "Verify the active filter consumer, source mapping, scale and allowed domain in this algorithm and OS, then a scoped write/readback and byte-identical rollback."
        }
}

internal data class InspectionValue<T>(val value: T?, val reason: String?, val evidence: List<String> = emptyList())
internal enum class InspectionReferenceClass(val wire: String, val label: String) {
    RAW("raw", "Riferimenti sui dati raw"),
    MODELED_LOOKUP("modeled_lookup", "Riferimenti modellati"),
    PC2_LABEL("pc2_label", "Riferimenti PC2"),
}

internal data class InspectionReference(val type: InspectionReferenceClass, val source: String, val scope: String)

internal data class InspectionFieldDetails(
    val origin: String,
    val interpretationReason: String,
    val editingDomainReason: String,
    val evidenceNeeded: String,
    val references: List<InspectionReference>,
)

internal data class InspectionLfoWords(val phase: Int, val initial: Int)
internal data class InspectionFunSelectors(val directory: Int, val inputA: Int, val inputB: Int)
internal data class InspectionLayer(
    val number: Int,
    val fields: Map<SoundInspectionField, InspectionValue<Int>>,
    val lfo: InspectionValue<InspectionLfoWords>,
    val funSelectors: InspectionValue<InspectionFunSelectors>,
    val instruction: InspectionValue<String>,
    val details: Map<SoundInspectionField, InspectionFieldDetails>,
)

internal data class InspectionProgram(
    val name: String,
    val model: String,
    val os: String,
    val format: String,
    val inputSha256: String,
    val provenance: List<String>,
    val layers: List<InspectionLayer>,
) {
    fun rawContextMatches(other: InspectionProgram): Boolean =
        model == other.model && os == other.os && format == other.format
}

internal enum class InspectionStatus(val wire: String) {
    EQUAL("equal"),
    DIFFERENT("different"),
    NOT_COMPARABLE("not_comparable"),
}

internal data class InspectionDifference(
    val layer: Int,
    val field: SoundInspectionField,
    val left: InspectionValue<Int>,
    val right: InspectionValue<Int>,
    val status: InspectionStatus,
    val reason: String,
    val evidenceNeeded: String,
)

internal data class SoundInspectionReport(
    val version: InspectionVersion,
    val program: InspectionProgram,
    val other: InspectionProgram?,
    val differences: List<InspectionDifference>,
)

internal class SoundInspectionTooLarge(val limitBytes: Int) : IllegalArgumentException()

/** Validates the CLI report. None of its assertions set device capabilities. */
internal object SoundInspectionDecoder {
    private enum class FactoryIdentity(val os: String, val format: String, val inputSha256: String) {
        OS101(
            "1.01",
            "pinned_pc1_os101_primary_compact",
            "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630",
        ),
        OS202(
            "2.02",
            "pinned_pc1_os202_primary_compact",
            "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725",
        ),
    }

    private val legacyFields = listOf(
        SoundInspectionField.LFO_PHASE, SoundInspectionField.LFO_SHAPE, SoundInspectionField.FUN_FUNCTION,
        SoundInspectionField.FUN_INPUT_A, SoundInspectionField.FUN_INPUT_B, SoundInspectionField.FILTER_COARSE,
    )

    private data class ProfileContext(
        val model: String,
        val os: String,
        val format: String,
        val inputSha256: String,
    ) {
        val factory: FactoryIdentity? get() = FactoryIdentity.entries.firstOrNull {
            it.os == os && it.format == format && it.inputSha256 == inputSha256
        }
        val supportsOs202Evidence: Boolean get() = model == "Kurzweil PC1X" && factory == FactoryIdentity.OS202
    }

    private fun fieldCatalog(version: InspectionVersion) = when (version) {
        InspectionVersion.V1 -> legacyFields
        InspectionVersion.V2 -> SoundInspectionField.entries.filterNot { it.isEnvelope }
        InspectionVersion.V3 -> SoundInspectionField.entries
    }.associateBy { it.id }

    internal fun supportsField(version: InspectionVersion, field: SoundInspectionField): Boolean =
        field.id in fieldCatalog(version)

    fun readBounded(stream: InputStream): ByteArray {
        val limit = InspectionVersion.V3.maxBytes
        val result = ByteArrayOutputStream()
        val buffer = ByteArray(4096)
        while (true) {
            val count = stream.read(buffer, 0, minOf(buffer.size, limit + 1 - result.size()))
            when {
                count < 0 -> return result.toByteArray()
                count > 0 -> result.write(buffer, 0, count)
                else -> {
                    val byte = stream.read()
                    if (byte < 0) return result.toByteArray()
                    result.write(byte)
                }
            }
            if (result.size() > limit) throw SoundInspectionTooLarge(limit)
        }
    }

    fun decode(bytes: ByteArray): SoundInspectionReport {
        val limit = InspectionVersion.V3.maxBytes
        if (bytes.size > limit) throw SoundInspectionTooLarge(limit)
        val text = Charsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString()
        val root = StrictProposalJson.parse(text, maxChars = limit)
        root.exact("schema_version", "editing_authorized", "program", "comparison")
        val version = InspectionVersion.entries.firstOrNull { it.wire == root.text("schema_version") } ?: invalid()
        if (bytes.size > version.maxBytes) throw SoundInspectionTooLarge(version.maxBytes)
        require(root.get("editing_authorized") == false)
        val fields = fieldCatalog(version)
        val left = program(root.getJSONObject("program"), version, fields)
        if (root.isNull("comparison")) return SoundInspectionReport(version, left, null, emptyList())

        val comparison = root.getJSONObject("comparison")
        comparison.exact("program", "fields")
        val right = program(comparison.getJSONObject("program"), version, fields)
        val rows = differences(comparison.getJSONArray("fields"), left, right, version, fields)
        return SoundInspectionReport(version, left, right, rows)
    }

    private fun program(
        obj: JSONObject,
        version: InspectionVersion,
        fields: Map<String, SoundInspectionField>,
    ): InspectionProgram {
        obj.exact("program", "model", "os", "format", "input_sha256", "provenance", "layers")
        val name = obj.text("program")
        val inputSha256 = obj.text("input_sha256")
        require(inputSha256.matches(Regex("[0-9a-f]{64}")))
        val context = ProfileContext(
            obj.oneOf("model", "Kurzweil PC1X", "UNKNOWN"),
            obj.oneOf("os", "1.01", "2.02", "UNKNOWN"),
            obj.oneOf(
                "format",
                "observed_form1_expanded_290_232",
                FactoryIdentity.OS101.format,
                FactoryIdentity.OS202.format,
            ),
            inputSha256,
        )
        val relatedFactory = FactoryIdentity.entries.firstOrNull {
            it.format == context.format || it.inputSha256 == context.inputSha256
        }
        require(relatedFactory == null || context.factory == relatedFactory)
        val layers = obj.getJSONArray("layers")
        require(layers.length() in 1..4)
        val decoded = List(layers.length()) { index ->
            layer(layers.getJSONObject(index), name, context, version, fields)
        }.sortedBy { it.number }
        require(decoded.map { it.number } == (1..decoded.size).toList())
        return InspectionProgram(
            name, context.model, context.os, context.format, inputSha256, obj.getJSONArray("provenance").texts(), decoded,
        )
    }

    private fun layer(
        obj: JSONObject,
        name: String,
        context: ProfileContext,
        version: InspectionVersion,
        fields: Map<String, SoundInspectionField>,
    ): InspectionLayer {
        obj.exact("layer", "fields", "predictions", "observations")
        val number = int(obj.get("layer"), 1..4)
        val rawFields = obj.getJSONObject("fields")
        require(rawFields.keys().asSequence().toSet() == fields.keys)
        val details = mutableMapOf<SoundInspectionField, InspectionFieldDetails>()
        val fieldValues = fields.values.associateWith { field ->
            val item = rawFields.getJSONObject(field.id)
            item.text("label")
            val interpretation = unknownReason(item.getJSONObject("interpretation"))
            val raw = raw(item.getJSONObject("raw"), field)
            if (version != InspectionVersion.V1) {
                details[field] = fieldDetails(item, field, raw, interpretation, context, number)
            } else {
                item.exact("label", "raw", "interpretation")
            }
            raw
        }

        val predictions = obj.getJSONObject("predictions")
        predictions.exact("lfo1_compiler_initial", "fun1_compiler_selectors")
        val lfo = value(predictions.getJSONObject("lfo1_compiler_initial")) {
            val words = it as? JSONObject ?: invalid()
            words.exact("phase_word", "initial_word")
            InspectionLfoWords(int(words.get("phase_word"), 0..65535), int(words.get("initial_word"), 0..65535))
        }
        val funSelectors = value(predictions.getJSONObject("fun1_compiler_selectors")) {
            val words = it as? JSONObject ?: invalid()
            words.exact("directory_selector", "input_a_word", "input_b_word")
            InspectionFunSelectors(
                int(words.get("directory_selector"), 0..255),
                int(words.get("input_a_word"), 0..65535),
                int(words.get("input_b_word"), 0..65535),
            )
        }
        val observations = obj.getJSONObject("observations")
        observations.exact("fun1_target_instruction")
        val instruction = value(observations.getJSONObject("fun1_target_instruction")) {
            require(it == "ADD.W" || it == "SUB.W")
            it as String
        }
        require(context.supportsOs202Evidence && number == 1 ||
            (lfo.value == null && funSelectors.value == null && instruction.value == null))
        val layer = InspectionLayer(number, fieldValues, lfo, funSelectors, instruction, details.toMap())
        if (version != InspectionVersion.V1) checkPredictionInputs(name, layer)
        return layer
    }

    private fun fieldDetails(
        item: JSONObject,
        field: SoundInspectionField,
        raw: InspectionValue<Int>,
        interpretation: String,
        context: ProfileContext,
        layer: Int,
    ): InspectionFieldDetails {
        item.exact("label", "raw", "interpretation", "origin", "context", "evidence_class", "references",
            "editing_domain", "evidence_needed")
        val fieldContext = item.getJSONObject("context")
        fieldContext.exact("model", "os", "format", "layer")
        require(fieldContext.get("model") == context.model && fieldContext.get("os") == context.os &&
            fieldContext.get("format") == context.format && int(fieldContext.get("layer"), 1..4) == layer)
        require(item.get("evidence_class") == if (raw.value != null) "raw" else "unproven")
        val refs = item.getJSONArray("references")
        val references = List(refs.length()) { index ->
            val obj = refs.getJSONObject(index)
            obj.exact("class", "source", "scope")
            val type = InspectionReferenceClass.entries.firstOrNull { it.wire == obj.text("class") } ?: invalid()
            if (context.factory == FactoryIdentity.OS101) require(type == InspectionReferenceClass.RAW)
            if (field.isEnvelope) require(type == InspectionReferenceClass.RAW)
            if (type == InspectionReferenceClass.MODELED_LOOKUP) {
                require(context.supportsOs202Evidence && raw.value != null &&
                    (field == SoundInspectionField.KEYMAP_A || field == SoundInspectionField.DSP_ALGORITHM))
            }
            InspectionReference(type, obj.text("source"), obj.text("scope"))
        }
        require(references.distinct().size == references.size)
        val origin = item.text("origin")
        val editingDomain = unknownReason(item.getJSONObject("editing_domain"))
        val evidenceNeeded = item.text("evidence_needed")
        if (field.isEnvelope) {
            validateEnvelopeDetails(field, context, origin, interpretation, editingDomain, evidenceNeeded, references)
        }
        return InspectionFieldDetails(origin, interpretation, editingDomain, evidenceNeeded, references)
    }

    private fun validateEnvelopeDetails(
        field: SoundInspectionField,
        context: ProfileContext,
        origin: String,
        interpretation: String,
        editingDomain: String,
        evidenceNeeded: String,
        references: List<InspectionReference>,
    ) {
        val tag = field.envelopeTag ?: invalid()
        val offset = field.envelopeOffset ?: invalid()
        require(field.width == 1)
        val expectedOrigin = if (context.factory != null) {
            "bounded compact tag 0x${tag.toString(16).uppercase().padStart(2, '0')} +$offset, 1 byte(s), big-endian"
        } else {
            val expandedStart = if (tag == 0x20) 70 else 102
            "observed Form 1 layer +${expandedStart + offset}, 1 byte(s), big-endian"
        }
        require(origin == expectedOrigin)
        require(interpretation == "PC1X consumer, musical meaning and units are unverified")
        require(editingDomain == "legal PC1X values for editing are not established")
        require(evidenceNeeded ==
            "Verify this OS/layer's envelope or ENVCTRL consumer, exact field meaning, legal domain and control effect, then a scoped write/readback and byte-identical rollback.")

        val expectedReference = when {
            context.factory == FactoryIdentity.OS101 && tag == 0x20 -> InspectionReference(
                InspectionReferenceClass.RAW, "PC1X-140 / PC1X-163 / PC1X-166",
                "Raw tag 0x20 coordinate transferred through byte-identical pinned Primary records; OS 1.01 tag-0x20 dispatch, ENVCTRL semantics and coefficient meaning remain unverified.",
            )
            context.factory == FactoryIdentity.OS101 -> InspectionReference(
                InspectionReferenceClass.RAW, "PC1X-115 / PC1X-153 / PC1X-163 / PC1X-166",
                "Raw tag 0x21 coordinate structurally anchored and transferred through byte-identical pinned Primary records; OS 1.01 timing meaning, runtime behavior and writability remain unverified.",
            )
            tag == 0x20 -> InspectionReference(
                InspectionReferenceClass.RAW, "PC1X-140",
                "Tag 0x20 is a bounded 16-byte raw block aligned to the expanded geometry in 11/11 examined layers; OS 1.01 dispatch, ENVCTRL semantics and coefficient meaning are not established.",
            )
            else -> InspectionReference(
                InspectionReferenceClass.RAW, "PC1X-115",
                "Tag 0x21 is a bounded 16-byte raw block aligned to expanded and historical layers 8/8; timing meaning, Natural-branch behavior and writability are not established.",
            )
        }
        require(references == listOf(expectedReference))
    }

    private fun checkPredictionInputs(name: String, layer: InspectionLayer) {
        val function = layer.fields.getValue(SoundInspectionField.FUN_FUNCTION).value
        layer.lfo.value?.let { words ->
            val phase = layer.fields.getValue(SoundInspectionField.LFO_PHASE).value ?: invalid()
            val shape = layer.fields.getValue(SoundInspectionField.LFO_SHAPE).value
            require(name == "Solar Lead" && phase in 0..3 && (shape == 20 || shape == 21) ||
                name == "Piano & Strings" && phase == 1 && shape == 20)
            val phaseWord = phase shl 14
            val doubled = phaseWord.toShort().toInt() * 2
            val folded = doubled and 0xFFFF
            val index = if (doubled in Short.MIN_VALUE..Short.MAX_VALUE) folded else folded xor 0xFFFF
            val initial = if (shape == 21) ((index.toShort().toInt() shr 1) + 16384) shr 2 else index
            require(words.phase == phaseWord && words.initial == initial)
        }
        layer.funSelectors.value?.let { words ->
            val inputA = layer.fields.getValue(SoundInspectionField.FUN_INPUT_A).value ?: invalid()
            val inputB = layer.fields.getValue(SoundInspectionField.FUN_INPUT_B).value ?: invalid()
            require(name in setOf("Solar Lead", "Classic E Piano", "Piano & Strings"))
            require(words.directory == function && words.inputA == (inputA shl 3) && words.inputB == (inputB shl 3))
        }
        layer.instruction.value?.let { opcode ->
            require(name == "Solar Lead" && (function == 1 && opcode == "ADD.W" || function == 2 && opcode == "SUB.W"))
        }
    }

    private fun differences(
        rows: JSONArray,
        left: InspectionProgram,
        right: InspectionProgram,
        version: InspectionVersion,
        fields: Map<String, SoundInspectionField>,
    ): List<InspectionDifference> {
        val leftLayers = left.layers.associateBy { it.number }
        val rightLayers = right.layers.associateBy { it.number }
        val layerNumbers = leftLayers.keys + rightLayers.keys
        val compatible = left.rawContextMatches(right)
        require(rows.length() == layerNumbers.size * fields.size)
        val keys = mutableSetOf<Pair<Int, SoundInspectionField>>()
        return List(rows.length()) { index ->
            val row = rows.getJSONObject(index)
            val keysExpected = arrayOf("layer", "id", "left", "right", "status", "reason", "evidence_needed")
            if (version != InspectionVersion.V1) {
                row.exact(*keysExpected, "basis", "semantic")
                require(row.get("basis") == "raw")
                val semanticReason = unknownReason(row.getJSONObject("semantic"))
                if (version == InspectionVersion.V3) {
                    require(semanticReason == "PC1X musical equivalence is unverified")
                }
            } else {
                row.exact(*keysExpected)
            }
            val layer = int(row.get("layer"), 1..4)
            val field = fields[row.text("id")] ?: invalid()
            require(layer in layerNumbers && keys.add(layer to field))
            val a = raw(row.getJSONObject("left"), field)
            val b = raw(row.getJSONObject("right"), field)
            require(matchesProfile(a, leftLayers[layer]?.fields?.getValue(field)))
            require(matchesProfile(b, rightLayers[layer]?.fields?.getValue(field)))
            val status = when {
                !compatible || a.value == null || b.value == null -> InspectionStatus.NOT_COMPARABLE
                a.value == b.value -> InspectionStatus.EQUAL
                else -> InspectionStatus.DIFFERENT
            }
            require(row.get("status") == status.wire)
            val reason = row.text("reason")
            val evidenceNeeded = row.text("evidence_needed")
            if (version == InspectionVersion.V3) {
                val expectedReason = when {
                    !compatible -> "different format, model or OS context"
                    a.value == null || b.value == null -> "layer or anchored field missing"
                    else -> "raw values in the same layout context"
                }
                require(reason == expectedReason)
                require(evidenceNeeded == field.comparisonEvidenceNeeded)
            }
            InspectionDifference(layer, field, a, b, status, reason, evidenceNeeded)
        }.sortedWith(compareBy({ it.layer }, { it.field.ordinal }))
    }

    private fun matchesProfile(row: InspectionValue<Int>, profile: InspectionValue<Int>?): Boolean =
        if (profile == null) row.value == null else row == profile

    private fun JSONObject.exact(vararg expected: String) {
        require(keys().asSequence().toSet() == expected.toSet())
    }

    private fun JSONObject.text(key: String) = text(get(key))
    private fun text(value: Any): String = (value as? String)?.takeIf { it.isNotBlank() } ?: invalid()
    private fun JSONObject.oneOf(key: String, vararg choices: String): String =
        text(key).also { require(it in choices) }

    private fun JSONArray.texts(): List<String> {
        require(length() > 0)
        return List(length()) { text(get(it)) }
    }

    private fun int(value: Any, range: IntRange): Int =
        (value as? Int)?.takeIf { it in range } ?: invalid()

    private fun unknownReason(obj: JSONObject): String {
        obj.exact("status", "reason")
        require(obj.get("status") == "unknown")
        return obj.text("reason")
    }

    private fun raw(obj: JSONObject, field: SoundInspectionField) = value(obj) { int(it, field.rawRange) }

    private fun <T> value(obj: JSONObject, decode: (Any) -> T): InspectionValue<T> =
        when (obj.get("status")) {
            "unknown" -> InspectionValue(null, unknownReason(obj))
            "known" -> {
                obj.exact("status", "value", "evidence")
                InspectionValue(decode(obj.get("value")), null, obj.getJSONArray("evidence").texts())
            }
            else -> invalid()
        }

    private fun invalid(): Nothing = throw IllegalArgumentException("Invalid sound inspection report")
}

internal sealed interface SoundInspectionSelection {
    data class Accepted(val report: SoundInspectionReport) : SoundInspectionSelection
    data class Failed(val message: String) : SoundInspectionSelection
}

internal data class SoundInspectionState(val report: SoundInspectionReport? = null, val error: String? = null) {
    fun afterSelection(selection: SoundInspectionSelection?): SoundInspectionState = when (selection) {
        null -> this
        is SoundInspectionSelection.Accepted -> SoundInspectionState(selection.report)
        is SoundInspectionSelection.Failed -> copy(error = selection.message)
    }
}
