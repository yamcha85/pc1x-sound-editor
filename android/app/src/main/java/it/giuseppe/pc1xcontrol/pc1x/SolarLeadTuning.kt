package it.giuseppe.pc1xcontrol.pc1x

/** App-side CC recipe editing for the documented default Solar Lead assignments. */
object SolarLeadTuning {
    val controls = listOf(6, 13, 91, 93)

    fun isSupported(preset: LibraryPreset): Boolean =
        preset.bankMsb == 0 && preset.bankLsb == 0 && preset.program == 80 &&
            controls.all { number -> preset.controls.count { it.controller == number } == 1 }

    fun update(preset: LibraryPreset, values: Map<Int, Int>): LibraryPreset {
        require(isSupported(preset))
        require(values.keys.all { it in controls } && values.values.all { it in 0..127 })
        return preset.copy(controls = preset.controls.map { control ->
            values[control.controller]?.let { control.copy(value = it) } ?: control
        })
    }
}
