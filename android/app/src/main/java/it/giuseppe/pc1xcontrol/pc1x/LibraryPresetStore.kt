package it.giuseppe.pc1xcontrol.pc1x

import android.content.Context

/** Stores app-side sound recipes. It never writes into PC1X program memory. */
class LibraryPresetStore(context: Context) {
    private val preferences = context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)

    fun load(): List<LibraryPreset> = preferences.getString(KEY_PRESETS, null)
        ?.let(LibraryPresetCodec::decode)
        ?: PresetBank.personal

    fun save(presets: List<LibraryPreset>) {
        preferences.edit().putString(KEY_PRESETS, LibraryPresetCodec.encode(presets)).apply()
    }

    private companion object {
        const val PREFERENCES = "pc1x_library"
        const val KEY_PRESETS = "presets_v1"
    }
}

/** Small versioned text codec keeps this feature dependency-free and JVM-testable. */
object LibraryPresetCodec {
    private const val VERSION = "v1"

    fun encode(presets: List<LibraryPreset>): String = buildString {
        appendLine(VERSION)
        presets.sortedBy { it.slot }.forEach { preset ->
            val fields = listOf(
                preset.slot.toString(),
                preset.name,
                preset.description,
                preset.bankMsb.toString(),
                preset.bankLsb.toString(),
                preset.program.toString(),
                preset.controls.takeIf { it.isNotEmpty() }
                    ?.joinToString(",") { "${it.controller}:${it.value}" }
                    ?: "-",
            )
            appendLine(fields.joinToString("|") { it.encodeHex() })
        }
    }.trimEnd()

    fun decode(encoded: String): List<LibraryPreset>? = runCatching {
        val lines = encoded.lineSequence().toList()
        require(lines.firstOrNull() == VERSION)
        val presets = lines.drop(1).filter(String::isNotBlank).map { line ->
            val fields = line.split('|').map { it.decodeHex() }
            require(fields.size == 7)
            val controls = fields[6].takeUnless { it == "-" }
                ?.split(',')?.filter(String::isNotBlank)?.map { item ->
                val (controller, value) = item.split(':', limit = 2).map(String::toInt)
                require(controller in 0..127 && value in 0..127)
                MidiControl(controller, value)
            }.orEmpty()
            LibraryPreset(
                slot = fields[0].toInt().also { require(it in 0..127) },
                name = fields[1].also { require(it.isNotBlank()) },
                description = fields[2],
                bankMsb = fields[3].toInt().also { require(it in 0..127) },
                bankLsb = fields[4].toInt().also { require(it in 0..127) },
                program = fields[5].toInt().also { require(it in 0..127) },
                controls = controls,
            )
        }
        require(presets.map { it.slot }.distinct().size == presets.size)
        presets
    }.getOrNull()

    private fun String.encodeHex(): String = encodeToByteArray().joinToString("") { "%02x".format(it) }

    private fun String.decodeHex(): String {
        require(length % 2 == 0)
        val bytes = chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        return bytes.decodeToString()
    }
}
