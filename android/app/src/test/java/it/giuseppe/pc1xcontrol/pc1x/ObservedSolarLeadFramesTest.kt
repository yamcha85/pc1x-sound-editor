package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class ObservedSolarLeadFramesTest {
    private fun original() = privateFixture("solar-user001-original.syx")

    @Test fun identifiesExactObservedFramesOnly() {
        val base = original()
        val copy = base.copyOf()
        assertEquals("Original User 001", ObservedSolarLeadFrames.identify(base)?.label)
        assertEquals("Single candidate filter change", ObservedSolarLeadFrames.identify(
            ResearchAudibleFilterProbe.generate(base).getOrThrow())?.label)
        assertEquals("Eight-field research variant", ObservedSolarLeadFrames.identify(
            ResearchAudibleBatchProbe.generate(base).getOrThrow())?.label)
        assertNull(ObservedSolarLeadFrames.identify(base.copyOf().apply { this[100] = (this[100].toInt() xor 1).toByte() }))
        assertArrayEquals(copy, base)
    }
}
