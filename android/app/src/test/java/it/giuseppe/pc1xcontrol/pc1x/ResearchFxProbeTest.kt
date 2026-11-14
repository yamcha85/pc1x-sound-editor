package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.security.MessageDigest

class ResearchFxProbeTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun generatesOnlyTheBoundedIntermediateFxVariant() {
        val original = fixture("solar-user001-original.syx")
        val preserved = original.copyOf()
        val candidate = ResearchFxProbe.generate(original).getOrThrow()
        assertArrayEquals(preserved, original)
        assertEquals(listOf(94, 1417), original.indices.filter { original[it] != candidate[it] })
        assertEquals(0x10, ExperimentalProgramBodyDecoder.decode(candidate)!![60].toInt() and 0xFF)
        assertTrue(ExperimentalProgramInspector.inspect(candidate)!!.candidateSumMatches)
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        assertEquals(ResearchFxProbe.GENERATED_SHA256, hash)
        assertTrue(ResearchFxProbe.generate(fixture("solar-user001-observed-3s.syx")).isFailure)
        assertTrue(ResearchFxProbe.generate(original.copyOf().apply { this[94] = 0x40 }).isFailure)
    }
}
