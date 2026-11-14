package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ResearchFreshCaptureGuardTest {
    private fun record(id: String, time: Long, hash: String, size: Int = 1419) = SysExCaptureRecord(
        id, time, "test", "test", 0, "", size, hash, "$id.syx",
    )

    @Test fun requiresTheLatestFullCaptureFromTheCurrentSession() {
        val original = record("original", 101, "expected")
        val shortReply = record("reply", 102, "reply", 16)
        val state = SysExVaultState(true, 100, records = listOf(shortReply, original))
        assertEquals(original, ResearchFreshCaptureGuard.originalInSession(state, "expected"))
        assertNull(ResearchFreshCaptureGuard.originalInSession(state.copy(capturing = false), "expected"))
        assertNull(ResearchFreshCaptureGuard.originalInSession(state.copy(captureStartedAtMillis = 103), "expected"))
        assertNull(ResearchFreshCaptureGuard.originalInSession(state.copy(captureStartedAtMillis = 101), "expected"))
        val other = record("other", 104, "different")
        assertNull(ResearchFreshCaptureGuard.originalInSession(state.copy(records = listOf(other, original)), "expected"))
    }
}
