package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ExperimentalKeymapInspectorTest {
    private fun fixture(name: String): ByteArray =
        privateFixture("$name")

    @Test fun readsFourSolarLeadKeymapCandidates() {
        val result = requireNotNull(ExperimentalKeymapInspector.inspect(fixture("solar-user001-original.syx")))
        assertEquals(listOf(174, 174, 177, 177), result.map { it.id })
        assertEquals(listOf("Sawtooth Wave", "Sawtooth Wave", "Saw Wave Dullest", "Saw Wave Dullest"),
            result.map { it.name })
    }

    @Test fun readsDifferentPianoAndStringsCandidatesAtSameOffsets() {
        val result = requireNotNull(ExperimentalKeymapInspector.inspect(fixture("piano-all-reference.syx")))
        assertEquals(listOf(20, 18, 16, 110), result.map { it.id })
        assertEquals(listOf("Piano 440 mp L", "Piano 440 mf L", "Piano 440 f L", "Stereo Strings"),
            result.map { it.name })
    }

    @Test fun rejectsChangedDump() {
        val bytes = fixture("solar-user001-original.syx")
        bytes[100] = ((bytes[100].toInt() + 1) and 0x7F).toByte()
        assertNull(ExperimentalKeymapInspector.inspect(bytes))
    }
}
