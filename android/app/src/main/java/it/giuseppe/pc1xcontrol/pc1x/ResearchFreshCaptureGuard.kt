package it.giuseppe.pc1xcontrol.pc1x

/** The latest full SysEx in this capture session must be the exact original. */
internal object ResearchFreshCaptureGuard {
    fun originalInSession(state: SysExVaultState, expectedSha256: String): SysExCaptureRecord? {
        val started = state.captureStartedAtMillis ?: return null
        if (!state.capturing) return null
        val latest = state.records.firstOrNull { it.capturedAtMillis > started && it.byteCount > 128 }
        return latest?.takeIf { it.sha256 == expectedSha256 }
    }
}
