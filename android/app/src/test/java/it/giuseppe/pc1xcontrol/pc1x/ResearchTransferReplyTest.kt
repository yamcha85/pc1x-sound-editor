package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ResearchTransferReplyTest {
    private fun bytes(hex: String) = hex.split(" ").map { it.toInt(16).toByte() }.toByteArray()

    @Test fun recognisesOnlyTheObservedTargetAndResponseShapes() {
        val accepted = bytes("F0 07 00 78 02 01 0A 01 02 00 00 00 00 09 42 F7")
        val rejected = bytes("F0 07 00 78 03 01 0A 01 02 00 00 00 00 09 42 01 F7")
        assertEquals(ResearchTransferReply.Reply(ResearchTransferReply.Kind.POSSIBLE_ACCEPT), ResearchTransferReply.inspect(accepted))
        assertEquals(ResearchTransferReply.Reply(ResearchTransferReply.Kind.POSSIBLE_REJECT, 1), ResearchTransferReply.inspect(rejected))
        assertNull(ResearchTransferReply.inspect(accepted.copyOf().apply { this[8] = 0x01 }))
        assertNull(ResearchTransferReply.inspect(accepted.copyOf().apply { this[4] = 0x03 }))
        assertNull(ResearchTransferReply.inspect(rejected.copyOf().apply { this[15] = 0x80.toByte() }))
        assertNull(ResearchTransferReply.inspect(accepted.copyOf(accepted.size - 1)))
    }
}
