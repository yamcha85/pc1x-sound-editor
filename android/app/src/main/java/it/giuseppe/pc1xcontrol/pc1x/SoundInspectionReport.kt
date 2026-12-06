package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.nio.ByteBuffer
import org.json.JSONArray
import org.json.JSONObject

internal enum class SoundInspectionField(val id: String, val label: String) {
    LFO_PHASE("lfo1_phase_candidate", "Phase"),
    LFO_SHAPE("lfo1_shape_candidate", "Shape"),
    FUN_FUNCTION("fun1_function_candidate", "Function"),
    FUN_INPUT_A("fun1_input_a_candidate", "Input A"),
    FUN_INPUT_B("fun1_input_b_candidate", "Input B"),
    FILTER_COARSE("filter_coarse_candidate_unverified", "Filter Coarse"),
}

internal data class InspectionValue<T>(val value: T?, val reason: String?, val evidence: List<String> = emptyList())
internal data class InspectionLfoWords(val phase: Int, val initial: Int)
internal data class InspectionFunSelectors(val directory: Int, val inputA: Int, val inputB: Int)
internal data class InspectionLayer(
    val number: Int,
    val fields: Map<SoundInspectionField, InspectionValue<Int>>,
    val lfo: InspectionValue<InspectionLfoWords>,
    val funSelectors: InspectionValue<InspectionFunSelectors>,
    val instruction: InspectionValue<String>,
)

internal data class InspectionProgram(
    val name: String,
    val model: String,
    val os: String,
    val format: String,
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
    val program: InspectionProgram,
    val other: InspectionProgram?,
    val differences: List<InspectionDifference>,
)

internal class SoundInspectionTooLarge : IllegalArgumentException()

/** Validates the CLI report. None of its assertions set device capabilities. */
internal object SoundInspectionDecoder {
    const val MAX_BYTES = 64 * 1024
    private const val VERSION = "pc1x-sound-inspection/1"
    private const val FACTORY = "pinned_pc1_os202_primary_compact"
    private val fields = SoundInspectionField.entries.associateBy { it.id }

    fun readBounded(stream: InputStream): ByteArray {
        val result = ByteArrayOutputStream()
        val buffer = ByteArray(4096)
        while (true) {
            val count = stream.read(buffer, 0, minOf(buffer.size, MAX_BYTES + 1 - result.size()))
            when {
                count < 0 -> return result.toByteArray()
                count > 0 -> result.write(buffer, 0, count)
                else -> {
                    val byte = stream.read()
                    if (byte < 0) return result.toByteArray()
                    result.write(byte)
                }
            }
            if (result.size() > MAX_BYTES) throw SoundInspectionTooLarge()
        }
    }

    fun decode(bytes: ByteArray): SoundInspectionReport {
        if (bytes.size > MAX_BYTES) throw SoundInspectionTooLarge()
        val text = Charsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString()
        val root = StrictProposalJson.parse(text)
        root.exact("schema_version", "editing_authorized", "program", "comparison")
        require(root.get("schema_version") == VERSION && root.get("editing_authorized") == false)
        val left = program(root.getJSONObject("program"))
        if (root.isNull("comparison")) return SoundInspectionReport(left, null, emptyList())

        val comparison = root.getJSONObject("comparison")
        comparison.exact("program", "fields")
        val right = program(comparison.getJSONObject("program"))
        return SoundInspectionReport(left, right, differences(comparison.getJSONArray("fields"), left, right))
    }

    private fun program(obj: JSONObject): InspectionProgram {
        obj.exact("program", "model", "os", "format", "input_sha256", "provenance", "layers")
        val name = obj.text("program")
        val model = obj.oneOf("model", "Kurzweil PC1X", "UNKNOWN")
        val os = obj.oneOf("os", "1.01", "2.02", "UNKNOWN")
        val format = obj.oneOf("format", "observed_form1_expanded_290_232", FACTORY)
        require(obj.text("input_sha256").matches(Regex("[0-9a-f]{64}")))
        val layers = obj.getJSONArray("layers")
        require(layers.length() in 1..4)
        val decoded = List(layers.length()) { index ->
            layer(layers.getJSONObject(index), model == "Kurzweil PC1X" && os == "2.02" && format == FACTORY)
        }.sortedBy { it.number }
        require(decoded.map { it.number } == (1..decoded.size).toList())
        return InspectionProgram(name, model, os, format, obj.getJSONArray("provenance").texts(), decoded)
    }

    private fun layer(obj: JSONObject, isFactory: Boolean): InspectionLayer {
        obj.exact("layer", "fields", "predictions", "observations")
        val number = int(obj.get("layer"), 1..4)
        val rawFields = obj.getJSONObject("fields")
        require(rawFields.keys().asSequence().toSet() == fields.keys)
        val fieldValues = fields.map { (id, field) ->
            val item = rawFields.getJSONObject(id)
            item.exact("label", "raw", "interpretation")
            item.text("label")
            unknownReason(item.getJSONObject("interpretation"))
            field to raw(item.getJSONObject("raw"))
        }.toMap()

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
        require(isFactory && number == 1 || (lfo.value == null && funSelectors.value == null && instruction.value == null))
        return InspectionLayer(number, fieldValues, lfo, funSelectors, instruction)
    }

    private fun differences(rows: JSONArray, left: InspectionProgram, right: InspectionProgram): List<InspectionDifference> {
        val leftLayers = left.layers.associateBy { it.number }
        val rightLayers = right.layers.associateBy { it.number }
        val layerNumbers = leftLayers.keys + rightLayers.keys
        val compatible = left.rawContextMatches(right)
        require(rows.length() == layerNumbers.size * fields.size)
        val keys = mutableSetOf<Pair<Int, SoundInspectionField>>()
        return List(rows.length()) { index ->
            val row = rows.getJSONObject(index)
            row.exact("layer", "id", "left", "right", "status", "reason", "evidence_needed")
            val layer = int(row.get("layer"), 1..4)
            val field = fields[row.text("id")] ?: invalid()
            require(layer in layerNumbers && keys.add(layer to field))
            val a = raw(row.getJSONObject("left"))
            val b = raw(row.getJSONObject("right"))
            require(matchesProfile(a, leftLayers[layer]?.fields?.getValue(field)))
            require(matchesProfile(b, rightLayers[layer]?.fields?.getValue(field)))
            val status = when {
                !compatible || a.value == null || b.value == null -> InspectionStatus.NOT_COMPARABLE
                a.value == b.value -> InspectionStatus.EQUAL
                else -> InspectionStatus.DIFFERENT
            }
            require(row.get("status") == status.wire)
            InspectionDifference(layer, field, a, b, status, row.text("reason"), row.text("evidence_needed"))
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

    private fun raw(obj: JSONObject) = value(obj) { int(it, 0..255) }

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
