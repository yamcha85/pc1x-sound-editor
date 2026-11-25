package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class SyntheticFilterPreviewTest {
    private val context = SyntheticFilterPreview.Context("1.01", "Synthetic Solar Lead", 0, "SYNTHETIC_UNKNOWN", true)
    private fun body() = ByteArray(1218).apply { this[474] = 0xF4.toByte() }

    @Test fun baselineIsReadOnlyAndUnchanged() {
        val input = body()
        val before = input.copyOf()
        val result = SyntheticFilterPreview.inspect(input, context, 0x00)
        assertTrue(result.accepted)
        assertEquals(0xF4, result.before)
        assertEquals(0, result.proposed)
        assertFalse(result.writable)
        assertFalse(result.exportAllowed)
        assertFalse(result.midiAllowed)
        assertArrayEquals(before, input)
    }

    @Test fun rejectsEveryWrongContextAndBaseline() {
        val invalid = listOf(
            context.copy(os = "2.02"), context.copy(program = "Solar Lead"),
            context.copy(layerIndex = 1), context.copy(algorithm = null),
            context.copy(algorithm = "unknown"), context.copy(identityVerified = false)
        )
        invalid.forEach { assertFalse(SyntheticFilterPreview.inspect(body(), it, 0).accepted) }
        assertFalse(SyntheticFilterPreview.inspect(ByteArray(986), context, 0).accepted)
        assertFalse(SyntheticFilterPreview.inspect(ByteArray(1218), context, 0).accepted)
        assertFalse(SyntheticFilterPreview.inspect(body(), context, null).accepted)
        assertFalse(SyntheticFilterPreview.inspect(body(), context, 1).accepted)
    }
}
