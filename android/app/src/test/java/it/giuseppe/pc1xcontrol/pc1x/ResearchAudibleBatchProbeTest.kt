package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class ResearchAudibleBatchProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatedFrameChangesOnlyEightExpectedDecodedFields() {
        val original = fixture("solar-user001-original.syx")
        val copy = original.copyOf()
        val generated = ResearchAudibleBatchProbe.generate(original).getOrThrow()
        assertArrayEquals(copy, original)
        assertEquals(listOf(498, 499, 504, 566, 567, 571, 573, 575, 576, 585, 1417), original.indices.filter { original[it] != generated[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(generated)!!
        assertEquals(listOf(414, 419, 474, 477, 479, 481, 482, 490), before.indices.filter { before[it] != after[it] })
        mapOf(414 to 99, 419 to 27, 474 to 0, 477 to 77, 479 to 212, 481 to 1, 482 to 99, 490 to 0).forEach { (i, v) -> assertEquals(v, after[i].toInt() and 0xff) }
        assertTrue(ExperimentalProgramInspector.inspect(generated)!!.candidateSumMatches)
    }

    @Test fun rejectsAnyOtherBaseline() {
        val original = fixture("solar-user001-original.syx")
        assertTrue(ResearchAudibleBatchProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchAudibleBatchProbe.generate(original.copyOf().apply { this[498] = 24 }).isFailure)
    }
}
