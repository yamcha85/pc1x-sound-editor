package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** Separate toy data only: no Program frames, parser, file, hardware or MIDI access. */
internal class SyntheticDraftHistory(private val clock: () -> Long = System::currentTimeMillis) {
    class Snapshot internal constructor(val id: Long, val timestampMs: Long, source: IntArray) {
        private val content = source.copyOf()
        val origin: String get() = "synthetic"
        val values: IntArray get() = content.copyOf()
        val digest: String = MessageDigest.getInstance("SHA-256")
            .digest(content.map(Int::toByte).toByteArray()).joinToString("") { "%02x".format(it) }
    }
    data class Difference(val slot: Int, val before: Int, val after: Int)
    data class Archive(val snapshots: List<Snapshot>, val cursor: Int, val nextId: Long)
    private val fixture = intArrayOf(0, 0, 0, 0)
    private val history = mutableListOf(Snapshot(0, clock(), fixture.copyOf()))
    private var cursor = 0
    private var nextId = 1L
    val snapshots: List<Snapshot> get() = history.toList()
    val current: Snapshot get() = history[cursor]
    val canUndo: Boolean get() = cursor > 0
    val canRedo: Boolean get() = cursor < history.lastIndex
    fun archive(): Archive = Archive(history.toList(), cursor, nextId)

    /** Synthetic slots are not PC1X parameters. Repeating the same value is a no-op. */
    fun setSlot(slot: Int, value: Int): Boolean {
        require(slot in fixture.indices && value in 0..9)
        val next = current.values
        if (next[slot] == value) return false
        next[slot] = value
        return commit(next)
    }
    /** Reset creates an undoable revision; a no-op keeps the redo branch. */
    fun reset(): Boolean = if (current.values.contentEquals(fixture)) false else commit(fixture.copyOf())
    fun undo(): Boolean { if (!canUndo) return false; cursor--; return true }
    fun redo(): Boolean { if (!canRedo) return false; cursor++; return true }
    /** Restoring creates a new, undoable revision rather than mutating a snapshot. */
    fun restore(id: Long): Boolean {
        val snapshot = history.firstOrNull { it.id == id } ?: throw IllegalArgumentException("Snapshot unavailable")
        val values = snapshot.values
        return if (values.contentEquals(current.values)) false else commit(values)
    }
    fun compare(aId: Long, bId: Long): List<Difference> {
        val a = history.firstOrNull { it.id == aId } ?: throw IllegalArgumentException("Snapshot unavailable")
        val b = history.firstOrNull { it.id == bId } ?: throw IllegalArgumentException("Snapshot unavailable")
        val av = a.values; val bv = b.values
        return av.indices.mapNotNull { if (av[it] == bv[it]) null else Difference(it, av[it], bv[it]) }
    }
    private fun commit(values: IntArray): Boolean {
        check(nextId < Long.MAX_VALUE) { "Revision ID exhausted" }
        while (history.lastIndex > cursor) history.removeAt(history.lastIndex)
        history.add(Snapshot(nextId++, clock(), values.copyOf()))
        if (history.size > MAX_REVISIONS) history.removeAt(0)
        cursor = history.lastIndex
        return true
    }
    companion object {
        const val MAX_REVISIONS = 12
        fun fromArchive(archive: Archive, clock: () -> Long = System::currentTimeMillis): SyntheticDraftHistory {
            require(archive.snapshots.size in 1..MAX_REVISIONS && archive.cursor in archive.snapshots.indices)
            require(archive.snapshots.all { it.id >= 0 && it.values.size == 4 && it.values.all { value -> value in 0..9 } })
            require(archive.snapshots.zipWithNext().all { (a, b) -> a.id < b.id })
            require(archive.nextId > archive.snapshots.last().id)
            return SyntheticDraftHistory(clock).apply {
                history.clear(); history.addAll(archive.snapshots.map { Snapshot(it.id, it.timestampMs, it.values) })
                cursor = archive.cursor; nextId = archive.nextId
            }
        }
    }
}
