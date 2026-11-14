package it.giuseppe.pc1xcontrol.pc1x

/** Matches only the two response shapes observed during the User 001 experiment. */
object ResearchTransferReply {
    enum class Kind { POSSIBLE_ACCEPT, POSSIBLE_REJECT }
    data class Reply(val kind: Kind, val code: Int? = null)

    fun inspect(bytes: ByteArray): Reply? {
        val prefix = byteArrayOf(0xF0.toByte(), 0x07, 0x00, 0x78)
        val targetAndSize = byteArrayOf(0x01, 0x0A, 0x01, 0x02, 0x00, 0x00, 0x00, 0x00, 0x09, 0x42)
        if (bytes.size !in 16..17 || !bytes.copyOfRange(0, 4).contentEquals(prefix) ||
            !bytes.copyOfRange(5, 15).contentEquals(targetAndSize) || bytes.last() != 0xF7.toByte()) return null
        return when {
            bytes.size == 16 && bytes[4] == 0x02.toByte() -> Reply(Kind.POSSIBLE_ACCEPT)
            bytes.size == 17 && bytes[4] == 0x03.toByte() && (bytes[15].toInt() and 0xFF) <= 0x7F ->
                Reply(Kind.POSSIBLE_REJECT, bytes[15].toInt() and 0x7F)
            else -> null
        }
    }
}

sealed interface ResearchTransferStatus {
    data object Idle : ResearchTransferStatus
    data object Queued : ResearchTransferStatus
    data object Sending : ResearchTransferStatus
    data object Waiting : ResearchTransferStatus
    data object PossibleAccept : ResearchTransferStatus
    data class PossibleReject(val code: Int) : ResearchTransferStatus
    data object ConflictingReplies : ResearchTransferStatus
    data object Timeout : ResearchTransferStatus
    data class Failed(val message: String) : ResearchTransferStatus
}

/** Serializes one test transfer, including replies that race with send completion. */
class ResearchTransferCoordinator(private val onStatus: (ResearchTransferStatus) -> Unit) {
    private var current: ResearchTransferStatus = ResearchTransferStatus.Idle
    private var attempt = 0L
    private var earlyReply: ResearchTransferReply.Reply? = null
    private var earlyConflict = false

    @Synchronized fun begin(): Long? {
        if (current == ResearchTransferStatus.Queued || current == ResearchTransferStatus.Sending ||
            current == ResearchTransferStatus.Waiting) return null
        attempt += 1
        earlyReply = null
        earlyConflict = false
        update(ResearchTransferStatus.Queued)
        return attempt
    }

    @Synchronized fun started(token: Long) {
        if (token == attempt && current == ResearchTransferStatus.Queued) update(ResearchTransferStatus.Sending)
    }

    @Synchronized fun response(reply: ResearchTransferReply.Reply) {
        when (current) {
            ResearchTransferStatus.Sending -> {
                if (earlyReply == null) earlyReply = reply else if (earlyReply != reply) earlyConflict = true
            }
            ResearchTransferStatus.Waiting -> update(reply.asStatus())
            else -> Unit
        }
    }

    @Synchronized fun completed(token: Long, result: Result<Unit>) {
        if (token != attempt || (current != ResearchTransferStatus.Queued && current != ResearchTransferStatus.Sending)) return
        val failure = result.exceptionOrNull()
        when {
            failure != null -> update(ResearchTransferStatus.Failed(failure.message ?: "Unknown error"))
            current == ResearchTransferStatus.Queued -> update(ResearchTransferStatus.Failed("Transfer did not start"))
            earlyConflict -> update(ResearchTransferStatus.ConflictingReplies)
            earlyReply != null -> update(earlyReply!!.asStatus())
            else -> update(ResearchTransferStatus.Waiting)
        }
    }

    @Synchronized fun timeout(token: Long) {
        if (token == attempt && current == ResearchTransferStatus.Waiting) update(ResearchTransferStatus.Timeout)
    }

    private fun ResearchTransferReply.Reply.asStatus(): ResearchTransferStatus = when (kind) {
        ResearchTransferReply.Kind.POSSIBLE_ACCEPT -> ResearchTransferStatus.PossibleAccept
        ResearchTransferReply.Kind.POSSIBLE_REJECT -> ResearchTransferStatus.PossibleReject(requireNotNull(code))
    }

    private fun update(status: ResearchTransferStatus) {
        current = status
        onStatus(status)
    }
}
