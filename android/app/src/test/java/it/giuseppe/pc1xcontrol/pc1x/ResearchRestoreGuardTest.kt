package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResearchRestoreGuardTest {
    private fun fixture(name: String) =
        privateFixture("$name")

    @Test fun acceptsOnlyTheExactOriginalUser001Capture() {
        val original = fixture("solar-user001-original.syx")
        val unchanged = original.copyOf()
        assertTrue(ResearchRestoreGuard.validate(original).isSuccess)
        assertArrayEquals(unchanged, original)
        assertTrue(ResearchRestoreGuard.validate(original.copyOf(original.size - 1)).isFailure)
        assertTrue(ResearchRestoreGuard.validate(original.copyOf().apply { this[100] = (this[100].toInt() xor 1).toByte() }).isFailure)
        assertTrue(ResearchRestoreGuard.validate(fixture("solar-knobc35.syx")).isFailure)
    }

    @Test fun observedThreeSecondTransferAcceptsOnlyItsExactCapture() {
        val observed = fixture("solar-user001-observed-3s.syx")
        assertTrue(ResearchRestoreGuard.validateObserved3s(observed).isSuccess)
        assertTrue(ResearchRestoreGuard.validateObserved3s(fixture("solar-user001-original.syx")).isFailure)
        assertTrue(ResearchRestoreGuard.validate(observed).isFailure)
        assertTrue(ResearchRestoreGuard.validateObserved3s(observed.copyOf().apply {
            this[94] = (this[94].toInt() xor 1).toByte()
        }).isFailure)
    }
}
