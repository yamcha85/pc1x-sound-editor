package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResearchAmpProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun onlyTheBoundedAmpCandidateIsGenerated() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val generated = ResearchAmpProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(604, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(506), before.indices.filter { before[it] != after[it] })
        assertEquals(5, after[506].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
        assertTrue(ResearchAmpProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchAmpProbe.generate(original.copyOf().apply { this[604] = 0x50 }).isFailure)
    }
}
