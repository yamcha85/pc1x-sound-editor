package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class ResearchSixFieldProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatedFrameChangesOnlySixExpectedDecodedFields() {
        val original = fixture("solar-user001-original.syx")
        val copy = original.copyOf()
        val generated = ResearchSixFieldProbe.generate(original).getOrThrow()
        assertArrayEquals(copy, original)
        assertEquals(listOf(498, 499, 504, 571, 573, 575, 576, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(414, 419, 477, 479, 481, 482), before.indices.filter { before[it] != after[it] })
        mapOf(414 to 99, 419 to 27, 477 to 77, 479 to 212, 481 to 1, 482 to 99).forEach { (i, v) -> assertEquals(v, after[i].toInt() and 0xff) }
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
    }

    @Test fun rejectsAnyOtherBaseline() {
        val original = fixture("solar-user001-original.syx")
        assertTrue(ResearchSixFieldProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchSixFieldProbe.generate(original.copyOf().apply { this[498] = 24 }).isFailure)
    }
}
