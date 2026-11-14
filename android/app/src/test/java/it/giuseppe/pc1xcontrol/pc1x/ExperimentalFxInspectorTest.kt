package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ExperimentalFxInspectorTest {
    private fun fixture(name: String): ByteArray =
        privateFixture("$name")

    @Test fun readsRecordedSolarLeadEffects() {
        val reference = requireNotNull(ExperimentalFxInspector.inspect(fixture("solar-fx-reference.syx")))
        assertEquals(200, reference.fxAId)
        assertEquals("Basic Chorus Delay", reference.fxAName)
        assertEquals(18, reference.fxBId)
        assertEquals("Sax Chamber", reference.fxBName)
        assertEquals("FX-B", reference.routing)
        assertTrue(reference.knownParameters.contains("FX-B Rvrb Time: 1.9s"))
        assertTrue(reference.knownParameters.contains("FX-A Mix Chorus: 50%"))
    }

    @Test fun distinguishesRealThreeSecondCaptureWithoutGuessingOtherValues() {
        val changed = requireNotNull(ExperimentalFxInspector.inspect(fixture("solar-fx-3s.syx")))
        assertTrue(changed.knownParameters.contains("FX-B Rvrb Time: 3.0s"))
        val distortion = requireNotNull(ExperimentalFxInspector.inspect(fixture("solar-fxa-335.syx")))
        assertEquals(335, distortion.fxAId)
        assertEquals("Synth Distortion", distortion.fxAName)
        assertFalse(distortion.knownParameters.any { it.startsWith("FX-A Mix Chorus") })
    }

    @Test fun refusesChangedFrameWithCandidateSumMismatch() {
        val bytes = fixture("solar-fx-reference.syx")
        bytes[100] = ((bytes[100].toInt() + 1) and 0x7F).toByte()
        assertNull(ExperimentalFxInspector.inspect(bytes))
    }
}
