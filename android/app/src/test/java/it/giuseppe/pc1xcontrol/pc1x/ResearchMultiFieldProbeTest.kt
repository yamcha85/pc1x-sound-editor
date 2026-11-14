package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResearchMultiFieldProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatesOnlyTheBoundedThreeFieldCandidate() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val generated = ResearchMultiFieldProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(499, 568, 569, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(415, 475, 476), before.indices.filter { before[it] != after[it] })
        assertEquals(53, after[415].toInt() and 0xFF)
        assertEquals(10, after[475].toInt() and 0xFF)
        assertEquals(2, after[476].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
        assertTrue(ResearchMultiFieldProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchMultiFieldProbe.generate(original.copyOf().apply { this[499] = 6 }).isFailure)
    }
}
