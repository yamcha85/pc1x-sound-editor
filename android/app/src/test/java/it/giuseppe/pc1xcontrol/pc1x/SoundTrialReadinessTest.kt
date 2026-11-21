package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test

class SoundTrialReadinessTest {
    private fun evidence(
        payload: Boolean = true,
        frame: Boolean = true,
        identity: Boolean = true,
        os101: Boolean = true,
        serializer: Boolean = true,
        writable: Int = 1,
        slot: Boolean = true,
        review: Boolean = false,
        confirmation: Boolean = false,
        readback: Boolean = false,
    ) = SoundTrialEvidence(payload, frame, identity, os101, serializer, writable, slot, review, confirmation, readback)

    @Test fun missingPayloadIsNotReady() {
        assertEquals(SoundTrialStage.NOT_READY, SoundTrialPreflight.evaluate(evidence(payload = false)).stage)
    }

    @Test fun unverifiedIdentityOsSerializerAndWriteFieldBlock() {
        assertEquals(SoundTrialStage.BLOCKED, SoundTrialPreflight.evaluate(evidence(identity = false)).stage)
        assertEquals(SoundTrialStage.BLOCKED, SoundTrialPreflight.evaluate(evidence(os101 = false)).stage)
        assertEquals(SoundTrialStage.BLOCKED, SoundTrialPreflight.evaluate(evidence(serializer = false)).stage)
        assertEquals(SoundTrialStage.BLOCKED, SoundTrialPreflight.evaluate(evidence(writable = 0)).stage)
    }

    @Test fun reviewedPayloadRequiresExplicitConfirmationAndReadbackToVerify() {
        assertEquals(SoundTrialStage.READY_FOR_REVIEW, SoundTrialPreflight.evaluate(evidence(review = false)).stage)
        assertEquals(SoundTrialStage.AWAITING_USER_CONFIRMATION, SoundTrialPreflight.evaluate(evidence(review = true)).stage)
        assertEquals(SoundTrialStage.VERIFIED, SoundTrialPreflight.evaluate(evidence(review = true, confirmation = true, readback = true)).stage)
    }

    @Test fun currentTrialPlanHasNoPayloadAndNeverEnablesTransmission() {
        assertEquals(SoundTrialStage.NOT_READY, CurrentPc1xSoundTrials.original.stage)
        assertEquals(SoundTrialStage.NOT_READY, CurrentPc1xSoundTrials.newSound.stage)
        assertFalse(CurrentPc1xSoundTrials.original.canTransmit)
        assertFalse(CurrentPc1xSoundTrials.newSound.canTransmit)
    }
}
