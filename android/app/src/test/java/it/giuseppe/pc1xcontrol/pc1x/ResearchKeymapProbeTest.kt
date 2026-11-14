package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.security.MessageDigest

class ResearchKeymapProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatesOnlyTheBoundedFirstLayerKeymapSwap() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val candidate = ResearchKeymapProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(543, 1417), original.indices.filter { original[it] != candidate[it] })
        val before = ExperimentalProgramBodyDecoder.decode(original)!!
        val after = ExperimentalProgramBodyDecoder.decode(candidate)!!
        assertEquals(listOf(453), before.indices.filter { before[it] != after[it] })
        assertEquals(177, after[453].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(candidate)!!.candidateSumMatches)
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        assertEquals(ResearchKeymapProbe.GENERATED_SHA256, hash)
        assertTrue(ResearchKeymapProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
    }
}
