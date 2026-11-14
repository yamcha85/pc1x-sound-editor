package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class ResearchTransferCoordinatorTest {
    private val statuses = mutableListOf<ResearchTransferStatus>()
    private val coordinator = ResearchTransferCoordinator { statuses += it }
    private val accept = ResearchTransferReply.Reply(ResearchTransferReply.Kind.POSSIBLE_ACCEPT)
    private val reject = ResearchTransferReply.Reply(ResearchTransferReply.Kind.POSSIBLE_REJECT, 1)

    @Test fun queuedAndSendingCannotBeTimedOutOrRetried() {
        val token = requireNotNull(coordinator.begin())
        coordinator.response(accept) // A stale response while queued cannot establish acceptance.
        coordinator.timeout(token)
        assertEquals(ResearchTransferStatus.Queued, statuses.last())
        assertNull(coordinator.begin())
        coordinator.started(token)
        coordinator.timeout(token)
        assertEquals(ResearchTransferStatus.Sending, statuses.last())
        assertNull(coordinator.begin())
        coordinator.completed(token, Result.success(Unit))
        assertEquals(ResearchTransferStatus.Waiting, statuses.last())
        assertNull(coordinator.begin())
        coordinator.timeout(token)
        assertEquals(ResearchTransferStatus.Timeout, statuses.last())
        assertNotNull(coordinator.begin())
    }

    @Test fun earlyReplyIsHeldUntilTransportCompletes() {
        val token = requireNotNull(coordinator.begin())
        coordinator.started(token)
        coordinator.response(accept)
        assertEquals(ResearchTransferStatus.Sending, statuses.last())
        coordinator.completed(token, Result.success(Unit))
        assertEquals(ResearchTransferStatus.PossibleAccept, statuses.last())
        coordinator.timeout(token)
        assertEquals(ResearchTransferStatus.PossibleAccept, statuses.last())
    }

    @Test fun failedTransportOverridesAnEarlyReply() {
        val token = requireNotNull(coordinator.begin())
        coordinator.started(token)
        coordinator.response(accept)
        coordinator.completed(token, Result.failure(IllegalStateException("partial")))
        assertEquals(ResearchTransferStatus.Failed("partial"), statuses.last())
    }

    @Test fun conflictingRepliesDuringSendAreNotReportedAsAcceptance() {
        val token = requireNotNull(coordinator.begin())
        coordinator.started(token)
        coordinator.response(accept)
        coordinator.response(reject)
        coordinator.completed(token, Result.success(Unit))
        assertEquals(ResearchTransferStatus.ConflictingReplies, statuses.last())
    }

    @Test fun rejectionAndStaleTimeoutAreIsolatedByAttempt() {
        val first = requireNotNull(coordinator.begin())
        coordinator.started(first)
        coordinator.completed(first, Result.success(Unit))
        coordinator.response(reject)
        assertEquals(ResearchTransferStatus.PossibleReject(1), statuses.last())
        val second = requireNotNull(coordinator.begin())
        coordinator.started(second)
        coordinator.completed(second, Result.success(Unit))
        coordinator.timeout(first)
        assertEquals(ResearchTransferStatus.Waiting, statuses.last())
        coordinator.response(accept)
        assertEquals(ResearchTransferStatus.PossibleAccept, statuses.last())
    }
}
