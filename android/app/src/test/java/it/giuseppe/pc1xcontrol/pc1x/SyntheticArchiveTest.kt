package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test
import java.io.IOException
import java.security.MessageDigest

class SyntheticArchiveTest {
    private class FakeStore : SyntheticArchiveStore {
        var bytes: ByteArray? = null
        var interrupt = false
        override fun read() = bytes?.copyOf()
        override fun write(bytes: ByteArray) {
            val candidate = bytes.copyOf()
            if (interrupt) throw IOException("interrupted before atomic replacement")
            this.bytes = candidate
        }
        override fun delete() { bytes = null }
    }
    private fun resign(bytes: ByteArray): ByteArray {
        val data = bytes.copyOf(); val body = data.copyOfRange(0, data.size - 32)
        MessageDigest.getInstance("SHA-256").digest(body).copyInto(data, data.size - 32)
        return data
    }
    @Test fun roundTripRestoresCursorRedoIdsTimestampsAndDefensiveCopies() {
        var now = 50L
        val history = SyntheticDraftHistory { now++ }
        history.setSlot(0, 1); history.setSlot(1, 2); history.undo()
        val bytes = SyntheticArchiveCodec.encode(history)
        val restored = SyntheticArchiveCodec.decode(bytes)
        assertEquals(1L, restored.current.id); assertTrue(restored.canRedo)
        assertEquals(51L, restored.current.timestampMs)
        assertEquals(history.current.digest, restored.current.digest)
        assertTrue(restored.redo()); assertArrayEquals(intArrayOf(1, 2, 0, 0), restored.current.values)
        assertTrue(restored.setSlot(2, 3)); assertEquals(3L, restored.current.id)
        bytes.fill(0); assertArrayEquals(intArrayOf(1, 2, 3, 0), restored.current.values)
        assertTrue(restored.reset()); assertTrue(restored.undo())
    }
    @Test fun invalidLengthChecksumsVersionRangeAndCursorAreRejected() {
        val original = SyntheticArchiveCodec.encode(SyntheticDraftHistory { 1 })
        fun corrupt(bytes: ByteArray) = try { SyntheticArchiveCodec.decode(bytes); false } catch (_: IllegalArgumentException) { true }
        assertTrue(corrupt(original.copyOf(original.size - 1)))
        assertTrue(corrupt(ByteArray(SyntheticArchiveCodec.MAX_BYTES + 1)))
        assertTrue(corrupt(original.copyOf().apply { this[25] = (this[25].toInt() xor 1).toByte() }))
        val version = resign(original.copyOf().apply { this[7] = 2 })
        try { SyntheticArchiveCodec.decode(version); fail("unsupported") } catch (_: SyntheticArchiveCodec.UnsupportedVersion) { }
        assertTrue(corrupt(resign(original.copyOf().apply { this[11] = 5 })))
        assertTrue(corrupt(resign(original.copyOf().apply { this[19] = 0 })))
        assertTrue(corrupt(resign(original.copyOf().apply { this[43] = 10 })))
        val invalidValue = original.copyOf().apply { this[43] = 10 }
        MessageDigest.getInstance("SHA-256").digest(invalidValue.copyOfRange(40, 44)).copyInto(invalidValue, 44)
        assertTrue(corrupt(resign(invalidValue)))
        assertTrue(corrupt(resign(original.copyOf().apply { this[23] = 13 })))
        assertTrue(corrupt(resign(original.copyOf().apply { this[51] = (this[51].toInt() xor 1).toByte() })))
    }
    @Test fun interruptedWriteKeepsPriorArchiveAndDeleteReturnsMissing() {
        val store = FakeStore(); val repo = SyntheticArchiveRepository(store)
        assertEquals(SyntheticArchiveRepository.Load.Missing, repo.load())
        val history = SyntheticDraftHistory { 1 }; history.setSlot(0, 3); repo.save(history)
        history.setSlot(0, 8); store.interrupt = true
        try { repo.save(history); fail("interrupted") } catch (_: IOException) { }
        val restored = (repo.load() as SyntheticArchiveRepository.Load.Found).history
        assertEquals(3, restored.current.values[0])
        store.bytes = byteArrayOf(1, 2, 3); assertEquals(SyntheticArchiveRepository.Load.Corrupt, repo.load())
        store.bytes = resign(SyntheticArchiveCodec.encode(history).apply { this[7] = 2 })
        assertEquals(SyntheticArchiveRepository.Load.Unsupported, repo.load())
        repo.delete(); assertEquals(SyntheticArchiveRepository.Load.Missing, repo.load())
    }
    @Test fun maxRevisionsAndMonotonicIdsRemainBoundedAfterRestore() {
        val h = SyntheticDraftHistory { 7 }; repeat(24) { h.setSlot(0, it % 9 + 1) }
        val restored = SyntheticArchiveCodec.decode(SyntheticArchiveCodec.encode(h))
        assertEquals(SyntheticDraftHistory.MAX_REVISIONS, restored.snapshots.size)
        val last = restored.current.id; restored.setSlot(1, 1); assertEquals(last + 1, restored.current.id)
        assertEquals(SyntheticDraftHistory.MAX_REVISIONS, restored.snapshots.size)
    }
}
