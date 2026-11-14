package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResearchResonanceProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun onlyTheBoundedResonanceCandidateIsGenerated() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val generated = ResearchResonanceProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(586, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(490), before.indices.filter { before[it] != after[it] })
        assertEquals(0xED, after[490].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
        assertTrue(ResearchResonanceProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchResonanceProbe.generate(original.copyOf().apply { this[586] = 0x40 }).isFailure)
    }
}
