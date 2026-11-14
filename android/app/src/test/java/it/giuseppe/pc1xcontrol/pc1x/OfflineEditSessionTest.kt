package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class OfflineEditSessionTest {
    private fun fixture(name: String): ByteArray = javaClass.classLoader!!
        .getResourceAsStream("research-codec-vectors.tsv")!!.bufferedReader().useLines { lines ->
            lines.first { it.startsWith("$name\t") }.split('\t')[3].chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        }

    @Test fun sessionCopiesInputAndResetPreservesOriginal() {
        for (count in listOf(1, 4)) {
            val input = fixture("frame$count")
            val session = OfflineEditSession.open(input)
            val initial = session.originalDigest()
            assertEquals(count, session.program.layers.size)
            assertTrue(session.compare().checksumMatches)
            assertTrue(session.compare().differences.isEmpty())
            assertFalse(session.undo())
            input[0] = 0
            assertArrayEquals(initial, session.originalDigest())
            assertArrayEquals(initial, session.draftDigest())
            session.reset()
            assertArrayEquals(initial, session.draftDigest())
            assertTrue(session.compare().differences.isEmpty())
            assertEquals(254, session.program.layers.last().fields.last().value)
        }
    }

    @Test fun rejectsInvalidAndDoesNotOfferWriteMethods() {
        for (name in listOf("header", "checksum", "padding", "form", "truncated", "multiple", "fragmented")) {
            try { OfflineEditSession.open(fixture(name)); fail("accepted $name") }
            catch (_: IllegalArgumentException) { }
        }
        try { OfflineEditSession.open(ByteArray(1501)); fail("accepted oversized input") }
        catch (_: IllegalArgumentException) { }
        val methods = OfflineEditSession::class.java.methods.map { it.name }
        assertFalse(methods.any { it in setOf("write", "export", "send", "edit", "setByte") })
    }
}
