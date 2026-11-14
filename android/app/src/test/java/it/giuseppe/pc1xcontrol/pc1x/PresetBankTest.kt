package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class PresetBankTest {
    @Test
    fun `library slots are unique and ordered`() {
        val slots = PresetBank.personal.map { it.slot }

        assertEquals(slots.sorted(), slots)
        assertEquals(slots.toSet().size, slots.size)
    }

    @Test
    fun `sherinian comparisons use documented secondary programs`() {
        val comparisons = PresetBank.personal.filter { it.name.startsWith("Sherinian") }

        assertEquals(listOf(83, 103, 90), comparisons.map { it.program })
        assertTrue(comparisons.all { it.bankMsb == 0 && it.bankLsb == 6 })
        assertTrue(comparisons.all { preset ->
            preset.controls.all { it.controller in 0..127 && it.value in 0..127 }
        })
    }
}
