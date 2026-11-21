package it.giuseppe.pc1xcontrol.pc1x
import org.junit.Assert.*
import org.junit.Test

class SyntheticTypedEditorTest {
    private val session = SyntheticTypedEditor.EditSession()
    private fun cmd(id: String, v: SyntheticTypedEditor.Value, layer: Int = 1, rev: Long = session.snapshot().revision) = SyntheticTypedEditor.EditCommand(id, layer, v, rev)
    private fun n(v: Int) = SyntheticTypedEditor.Value.Number(v)
    private fun c(v: String) = SyntheticTypedEditor.Value.Choice(v)
    @Test fun rejectsInvalidAndUnverifiedWithoutMutation() {
        val start = session.snapshot()
        listOf(cmd("real.pc1x.filter", n(3)), cmd("TEST_ONLY.level", n(10)), cmd("TEST_ONLY.level", c("on")),
            cmd("TEST_ONLY.mode", c("bad")), cmd("TEST_ONLY.layer2", n(2)), cmd("TEST_ONLY.depth", n(1)),
            cmd("TEST_ONLY.level", n(1), rev = 99)).forEach { assertTrue(session.apply(it) is SyntheticTypedEditor.Result.Rejected) }
        assertEquals(start, session.snapshot())
    }
    @Test fun previewHistoryDependenciesLayersAndRollback() {
        val base = session.savepoint(); val mode = cmd("TEST_ONLY.mode", c("on"))
        assertTrue(session.preview(mode) is SyntheticTypedEditor.Result.Preview); assertEquals(base, session.snapshot().revision)
        session.apply(mode); val stale = cmd("TEST_ONLY.depth", n(7)); session.apply(stale)
        val save = session.savepoint(); session.apply(cmd("TEST_ONLY.layer2", n(4), layer = 2))
        assertEquals(3, session.diff(base, session.snapshot().revision).size)
        assertTrue(session.undo()); assertEquals(save, session.snapshot().revision); assertTrue(session.redo())
        assertTrue(session.rollback(base)); assertEquals(listOf(0, 0, 0, 0), session.snapshot().slots)
        assertTrue(session.apply(stale) is SyntheticTypedEditor.Result.Rejected); assertTrue(session.undo())
        assertEquals(4, session.snapshot().slots[3])
    }
}
