package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class SolarLeadTuningTest {
    @Test fun `updating tone retains unrelated controls and slot`() {
        val original = PresetBank.personal.first { it.name == "Rudess Lead" }
        val updated = SolarLeadTuning.update(original, mapOf(6 to 90, 13 to 42))
        assertEquals(original.slot, updated.slot)
        assertEquals(90, updated.controls.first { it.controller == 6 }.value)
        assertEquals(42, updated.controls.first { it.controller == 13 }.value)
        assertEquals(original.controls.filter { it.controller !in listOf(6, 13) }, updated.controls.filter { it.controller !in listOf(6, 13) })
        assertEquals(102, original.controls.first { it.controller == 6 }.value)
    }

    @Test fun `tuning only supports known program and unambiguous cc values`() {
        val original = PresetBank.personal.first { it.name == "Rudess Lead" }
        assertTrue(SolarLeadTuning.isSupported(original))
        assertFalse(SolarLeadTuning.isSupported(original.copy(program = 81)))
        assertFalse(SolarLeadTuning.isSupported(original.copy(controls = original.controls.filterNot { it.controller == 6 })))
        assertFalse(SolarLeadTuning.isSupported(original.copy(controls = original.controls + MidiControl(6, 12))))
    }

    @Test(expected = IllegalArgumentException::class)
    fun `rejects invalid parameter values`() {
        SolarLeadTuning.update(PresetBank.personal.first(), mapOf(6 to 128))
    }
}
