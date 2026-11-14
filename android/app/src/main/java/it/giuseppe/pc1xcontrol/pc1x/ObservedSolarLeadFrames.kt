package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** Read-only identification of exact User 001 frames actually returned by the PC1X. */
object ObservedSolarLeadFrames {
    data class Observation(val label: String, val detail: String)

    private val known = mapOf(
        ResearchRestoreGuard.ORIGINAL_SHA256 to Observation(
            "Original User 001", "Verified backup and rollback reference."),
        ResearchFilterProbe.GENERATED_SHA256 to Observation(
            "Single candidate filter step", "One byte changed; returned by PC1X. Meaning remains a PC2 hypothesis."),
        ResearchAudibleFilterProbe.GENERATED_SHA256 to Observation(
            "Single candidate filter change", "One byte changed; returned by PC1X. A listener noticed a difference after restoring the original."),
        ResearchResonanceProbe.GENERATED_SHA256 to Observation(
            "Single candidate resonance step", "One byte changed; returned by PC1X. Meaning remains a PC2 hypothesis."),
        ResearchMultiFieldProbe.GENERATED_SHA256 to Observation(
            "Three-field research variant", "Three bytes changed together; returned by PC1X. Individual meanings remain hypotheses."),
        ResearchAudibleBatchProbe.GENERATED_SHA256 to Observation(
            "Eight-field research variant", "Eight bytes changed together; returned by PC1X. A listener reported a recognizable difference."),
    )

    /** Unknown frames must never inherit labels from similar data. */
    fun identify(bytes: ByteArray): Observation? {
        val hash = MessageDigest.getInstance("SHA-256").digest(bytes)
            .joinToString("") { "%02x".format(it) }
        return known[hash]
    }
}
