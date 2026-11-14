package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResearchFilterProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatesOnlyTheBoundedFilterCandidate() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val generated = ResearchFilterProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(567, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(474), before.indices.filter { before[it] != after[it] })
        assertEquals(0xF5, after[474].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
        assertTrue(ResearchFilterProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchFilterProbe.generate(original.copyOf().apply { this[567] = 0x6A }).isFailure)
    }
}
