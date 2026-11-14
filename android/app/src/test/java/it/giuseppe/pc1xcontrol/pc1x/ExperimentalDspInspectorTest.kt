package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ExperimentalDspInspectorTest {
    private fun fixture(name: String): ByteArray =
        privateFixture("$name")

    @Test fun readsSolarLeadLayerFunctions() {
        val layers = requireNotNull(ExperimentalDspInspector.inspect(fixture("solar-user001-original.syx")))
        assertEquals(listOf(1, 1, 1, 1), layers.map { it.algorithmId })
        assertEquals(listOf(listOf(2, 19, 1), listOf(2, 19, 1),
            listOf(2, 60, 1), listOf(2, 60, 1)), layers.map { it.functionIds })
    }

    @Test fun readsDifferentPianoLayerFunctions() {
        val layers = requireNotNull(ExperimentalDspInspector.inspect(fixture("piano-all-reference.syx")))
        assertEquals(listOf(2, 1, 2, 2), layers.map { it.algorithmId })
        assertEquals(listOf(listOf(22, 60, 1), listOf(5, 60, 1),
            listOf(22, 60, 1), listOf(15, 15, 1)), layers.map { it.functionIds })
    }

    @Test fun refusesChangedFrame() {
        val bytes = fixture("solar-user001-original.syx")
        bytes[100] = ((bytes[100].toInt() + 1) and 0x7F).toByte()
        assertNull(ExperimentalDspInspector.inspect(bytes))
    }
}
