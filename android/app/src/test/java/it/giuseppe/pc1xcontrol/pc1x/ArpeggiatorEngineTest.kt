package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ArpeggiatorEngineTest {
    @Test
    fun `step intervals use musical divisions in milliseconds`() {
        assertEquals(500L, arpeggiatorStepIntervalMs(120, ArpDivision.QUARTER))
        assertEquals(250L, arpeggiatorStepIntervalMs(120, ArpDivision.EIGHTH))
        assertEquals(125L, arpeggiatorStepIntervalMs(120, ArpDivision.SIXTEENTH))
        assertEquals(167L, arpeggiatorStepIntervalMs(120, ArpDivision.TRIPLET))
    }

    @Test
    fun `new born preset has coherent startup values`() {
        val preset = ArpPresets.museStyles.first()

        assertEquals("Muse · New Born Pulse", preset.name)
        assertEquals(136, preset.bpm)
        assertEquals(ArpDivision.SIXTEENTH, preset.division)
        assertEquals(ArpPattern.UP, preset.pattern)
        assertEquals(2, preset.octaves)
        assertEquals(55, preset.gate)
        assertEquals(110L, arpeggiatorStepIntervalMs(preset.bpm, preset.division))
    }

    @Test
    fun `directions produce the expected indexes`() {
        assertEquals(listOf(0, 1, 2, 0), (0..3).map { arpeggiatorIndex(ArpPattern.UP, it, 3) })
        assertEquals(listOf(2, 1, 0, 2), (0..3).map { arpeggiatorIndex(ArpPattern.DOWN, it, 3) })
        assertEquals(listOf(0, 1, 2, 1, 0), (0..4).map { arpeggiatorIndex(ArpPattern.UP_DOWN, it, 3) })
        assertTrue((0 until 100).all { arpeggiatorIndex(ArpPattern.RANDOM, it, 3) in 0..2 })
    }

    @Test
    fun `all style presets stay inside supported parameter ranges`() {
        assertTrue(ArpPresets.museStyles.isNotEmpty())
        ArpPresets.museStyles.forEach { preset ->
            assertTrue(preset.bpm in 30..300)
            assertTrue(preset.octaves in 1..3)
            assertTrue(preset.gate in 10..100)
            assertTrue(arpeggiatorStepIntervalMs(preset.bpm, preset.division) > 0)
        }
    }

    @Test
    fun `octave expansion drops out of range notes instead of repeating note 127`() {
        val steps = buildArpeggiatorSteps(linkedMapOf(108 to 100, 120 to 90), octaves = 3)

        assertEquals(listOf(108, 120, 120), steps.map { it.note })
        assertFalse(steps.any { it.note == 127 })
        assertEquals(listOf(100, 90, 100), steps.map { it.velocity })
    }

    @Test
    fun `latch retains a released chord but replaces it when a new chord starts`() {
        val pool = ArpeggiatorNotePool()
        assertFalse(pool.noteOn(48, 90, latch = true))
        assertFalse(pool.noteOn(52, 100, latch = true))
        assertFalse(pool.noteOn(55, 110, latch = true))
        pool.noteOff(48, latch = true)
        pool.noteOff(52, latch = true)
        pool.noteOff(55, latch = true)
        assertEquals(setOf(48, 52, 55), pool.snapshot().keys)

        assertTrue(pool.noteOn(50, 95, latch = true))
        assertEquals(setOf(50), pool.snapshot().keys)
        assertFalse(pool.noteOn(53, 105, latch = true))
        assertEquals(setOf(50, 53), pool.snapshot().keys)
    }

    @Test
    fun `latch off removes each released note`() {
        val pool = ArpeggiatorNotePool()
        pool.noteOn(60, 100, latch = false)
        pool.noteOn(64, 100, latch = false)
        pool.noteOff(60, latch = false)
        assertEquals(setOf(64), pool.snapshot().keys)
        pool.noteOff(64, latch = false)
        assertTrue(pool.isEmpty())
    }
}
