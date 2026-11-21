package it.giuseppe.pc1xcontrol.pc1x

/** Evidence required before a named A/B sound trial can be considered safe. */
data class SoundTrialEvidence(
    val payloadAvailable: Boolean,
    val frameValidated: Boolean,
    val programIdentityVerified: Boolean,
    val pc1xOs101Verified: Boolean,
    val serializerVerified: Boolean,
    val writableFieldsVerified: Int,
    val destinationSlotConfirmed: Boolean,
    val reviewComplete: Boolean,
    val userConfirmedPayloadAndSlot: Boolean,
    val readbackMatches: Boolean,
)

enum class SoundTrialStage {
    NOT_READY,
    READY_FOR_REVIEW,
    AWAITING_USER_CONFIRMATION,
    VERIFIED,
    BLOCKED,
}

data class SoundTrialReadiness(val stage: SoundTrialStage, val reason: String) {
    val canTransmit: Boolean = false // This screen intentionally has no TX implementation.
}

object SoundTrialPreflight {
    fun evaluate(evidence: SoundTrialEvidence): SoundTrialReadiness {
        if (!evidence.payloadAvailable) {
            return SoundTrialReadiness(SoundTrialStage.NOT_READY, "No verified Program payload is available for this sound.")
        }
        if (!evidence.frameValidated || !evidence.programIdentityVerified || !evidence.pc1xOs101Verified) {
            return SoundTrialReadiness(SoundTrialStage.BLOCKED, "Frame, Program identity, and PC1X OS 1.01 compatibility must all be verified.")
        }
        if (!evidence.serializerVerified || evidence.writableFieldsVerified <= 0) {
            return SoundTrialReadiness(SoundTrialStage.BLOCKED, "No verified PC1X serializer and writable-field allowlist are available.")
        }
        if (!evidence.destinationSlotConfirmed) {
            return SoundTrialReadiness(SoundTrialStage.READY_FOR_REVIEW, "Payload is ready for review; destination slot is not confirmed.")
        }
        if (!evidence.reviewComplete) {
            return SoundTrialReadiness(SoundTrialStage.READY_FOR_REVIEW, "Review the exact payload, Program identity, OS, and destination slot.")
        }
        if (!evidence.userConfirmedPayloadAndSlot) {
            return SoundTrialReadiness(SoundTrialStage.AWAITING_USER_CONFIRMATION, "Waiting for explicit confirmation of this payload and destination slot.")
        }
        if (evidence.readbackMatches) {
            return SoundTrialReadiness(SoundTrialStage.VERIFIED, "Readback matched the reviewed payload.")
        }
        return SoundTrialReadiness(SoundTrialStage.AWAITING_USER_CONFIRMATION, "Confirmation is recorded; a separately authorized test and matching readback are still required.")
    }
}

/** Current evidence from PC1X-044; both payloads are intentionally absent. */
object CurrentPc1xSoundTrials {
    val original = SoundTrialPreflight.evaluate(
        SoundTrialEvidence(
            payloadAvailable = false,
            frameValidated = false,
            programIdentityVerified = false,
            pc1xOs101Verified = false,
            serializerVerified = false,
            writableFieldsVerified = 0,
            destinationSlotConfirmed = false,
            reviewComplete = false,
            userConfirmedPayloadAndSlot = false,
            readbackMatches = false,
        ),
    )

    val newSound = SoundTrialPreflight.evaluate(
        SoundTrialEvidence(
            payloadAvailable = false,
            frameValidated = false,
            programIdentityVerified = false,
            pc1xOs101Verified = false,
            serializerVerified = false,
            writableFieldsVerified = 0,
            destinationSlotConfirmed = false,
            reviewComplete = false,
            userConfirmedPayloadAndSlot = false,
            readbackMatches = false,
        ),
    )
}
