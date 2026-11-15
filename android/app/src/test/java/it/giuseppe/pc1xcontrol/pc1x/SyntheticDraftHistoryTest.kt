package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class SyntheticDraftHistoryTest {
    @Test fun snapshotsAreIsolatedDeterministicAndClockControlled() {
        val source = intArrayOf(1, 2, 3, 4)
        val detached = SyntheticDraftHistory.Snapshot(99, 0, source)
        source[0] = 9
        assertEquals(1, detached.values[0])
        var time = 10L
        val h = SyntheticDraftHistory { time++ }
        val original = h.current
        val leaked = original.values; leaked[0] = 8
        assertArrayEquals(intArrayOf(0, 0, 0, 0), original.values)
        assertEquals("synthetic", original.origin); assertEquals(10L, original.timestampMs)
        assertTrue(h.setSlot(0, 3)); assertEquals(11L, h.current.timestampMs)
        val digest = h.current.digest
        assertFalse(h.setSlot(0, 3)); assertEquals(2, h.snapshots.size)
        assertEquals(listOf(SyntheticDraftHistory.Difference(0, 0, 3)), h.compare(original.id, h.current.id))
        assertTrue(h.undo()); assertEquals(original.digest, h.current.digest)
        assertTrue(h.redo()); assertEquals(digest, h.current.digest)
    }
    @Test fun resetIsUndoableAndNewChangesDiscardRedo() {
        val h = SyntheticDraftHistory { 42 }
        h.setSlot(0, 1); val oldId = h.current.id
        h.setSlot(1, 2); assertTrue(h.undo()); assertTrue(h.canRedo)
        h.setSlot(0, 4); assertFalse(h.canRedo)
        assertTrue(h.reset()); assertArrayEquals(intArrayOf(0, 0, 0, 0), h.current.values)
        assertTrue(h.undo()); assertEquals(4, h.current.values[0])
        assertTrue(h.compare(oldId, h.current.id).isNotEmpty())
        assertTrue(h.restore(oldId)); assertEquals(1, h.current.values[0]); assertFalse(h.canRedo)
        assertFalse(h.restore(oldId)); assertTrue(h.undo()); assertEquals(4, h.current.values[0])
    }
    @Test fun boundedAndRejectsInvalidSlotsAndMissingVersions() {
        val h = SyntheticDraftHistory { 0 }
        repeat(25) { h.setSlot(0, (it % 9) + 1) }
        assertEquals(SyntheticDraftHistory.MAX_REVISIONS, h.snapshots.size)
        try { h.compare(0, h.current.id); fail("evicted version") } catch (_: IllegalArgumentException) { }
        try { h.setSlot(4, 1); fail("invalid slot") } catch (_: IllegalArgumentException) { }
        try { h.setSlot(0, 10); fail("invalid value") } catch (_: IllegalArgumentException) { }
        val methods = SyntheticDraftHistory::class.java.methods.map { it.name.lowercase() }
        assertFalse(methods.any { it.contains("midi") || it.contains("usb") || it.contains("export") || it.contains("file") || it == "send" })
    }
    @Test fun sameContentHasSameDigestAcrossHistories() {
        val a = SyntheticDraftHistory { 1 }; val b = SyntheticDraftHistory { 99 }
        a.setSlot(1, 7); b.setSlot(1, 7)
        assertEquals(a.current.digest, b.current.digest)
        assertTrue(a.compare(a.current.id, a.current.id).isEmpty())
    }
}
