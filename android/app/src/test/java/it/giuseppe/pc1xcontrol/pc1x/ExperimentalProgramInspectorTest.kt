package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.assertFalse
import org.junit.Test

class ExperimentalProgramInspectorTest {
    private fun fixture(name: String): ByteArray =
        privateFixture("$name")

    @Test fun readsObservedPianoControllersWithoutMutatingDump() {
        val bytes = fixture("piano-all-reference.syx")
        val original = bytes.copyOf()
        val result = requireNotNull(ExperimentalProgramInspector.inspect(bytes))
        assertEquals("Piano & Strings", result.name)
        assertEquals(127, result.modWheel)
        assertEquals(35, result.knobC)
        assertEquals(127, result.knobD)
        assertEquals(0, result.sw2)
        assertEquals(0, result.sw4)
        assertArrayEquals(original, bytes)
    }

    @Test fun readsSharedSwitchFieldsIndependently() {
        val sw2 = requireNotNull(ExperimentalProgramInspector.inspect(fixture("piano-sw2-127.syx")))
        val sw4 = requireNotNull(ExperimentalProgramInspector.inspect(fixture("piano-sw4-127.syx")))
        assertEquals(127, sw2.sw2)
        assertEquals(0, sw2.sw4)
        assertEquals(127, sw2.knobD)
        assertEquals(127, sw4.sw4)
        assertEquals(0, sw4.sw2)
        assertEquals(35, sw4.knobC)
    }

    @Test fun readsSolarLeadWithDifferentNameLength() {
        val knobC = requireNotNull(ExperimentalProgramInspector.inspect(fixture("solar-knobc35.syx")))
        val knobD = requireNotNull(ExperimentalProgramInspector.inspect(fixture("solar-knobd35.syx")))
        assertEquals("Solar Lead", knobC.name)
        assertEquals(35, knobC.knobC)
        assertEquals(0, knobC.modWheel)
        assertEquals(35, knobD.knobD)
        assertEquals(0, knobD.knobC)
        assertEquals(23, knobC.nameTerminatorOffset)
    }

    @Test fun refusesUnsupportedOrCorruptedFrames() {
        val original = fixture("solar-knobc35.syx")
        assertNotNull(ExperimentalProgramInspector.inspect(original))
        assertNull(ExperimentalProgramInspector.inspect(original.copyOf(original.size - 1)))
        val invalidData = original.copyOf().apply { this[50] = 0x90.toByte() }
        assertNull(ExperimentalProgramInspector.inspect(invalidData))
        val unknownName = original.copyOf().apply { this[13] = 'X'.code.toByte() }
        assertNull(ExperimentalProgramInspector.inspect(unknownName))
        val unknownHeader = original.copyOf().apply { this[4] = 0x08 }
        assertNull(ExperimentalProgramInspector.inspect(unknownHeader))
    }

    @Test fun experimentalSumMatchesRealSamplesAndDetectsSingleByteChange() {
        listOf("piano-all-reference.syx", "piano-sw2-127.syx", "piano-sw4-127.syx", "solar-knobc35.syx", "solar-knobd35.syx").forEach { name ->
            val bytes = fixture(name)
            assertTrue(name, requireNotNull(ExperimentalProgramInspector.inspect(bytes)).candidateSumMatches)
            val changed = bytes.copyOf().apply { this[100] = ((this[100].toInt() + 1) and 0x7F).toByte() }
            assertFalse(name, requireNotNull(ExperimentalProgramInspector.inspect(changed)).candidateSumMatches)
        }
    }
}
