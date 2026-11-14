package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

/**
 * PC1X-019: synthetic-only proof that candidate PC2 mappings do not grant edit authority.
 * This is not a hardware audio / compatibility test.
 */
class ResearchEditEvidenceGuardTest {
    private fun syntheticFrame4(): ByteArray {
        val resource = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
        val hex = resource.bufferedReader().useLines { it.first { row -> row.startsWith("frame4\t") }.split('\t')[3] }
        return hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    }

    @Test fun validSyntheticProgramStillCannotBecomeEditableViaSolarLeadResearchGuard() {
        val frame = syntheticFrame4()
        val snapshot = frame.copyOf()
        assertTrue(ResearchProgramCodec.frame(frame).checksumValidated)
        assertTrue(ResearchRestoreGuard.validate(frame).isFailure)
        assertTrue(ExperimentalSolarLeadDraft.create(frame, emptySet()).isFailure)
        assertTrue(ExperimentalSolarLeadDraft.create(
            frame, setOf(ExperimentalSolarLeadDraft.Change.SOURCE_LAYER1_177)).isFailure)
        assertTrue(ExperimentalSolarLeadDraft.create(
            frame, setOf(ExperimentalSolarLeadDraft.Change.FILTER_OCTAVE_CANDIDATE)).isFailure)
        assertArrayEquals(snapshot, frame)
    }

    @Test fun readOnlySessionDoesNotExposeAnyEditWriteExportOrMIDIOutput() {
        val session = OfflineEditSession.open(syntheticFrame4())
        assertEquals(0, session.compare().differences.size)
        assertTrue(session.compare().checksumMatches)
        assertFalse(session.undo())
        val methods = OfflineEditSession::class.java.methods.map { it.name.lowercase() }
        assertFalse(methods.any { it in setOf("edit", "write", "export", "send", "setbyte", "patch", "commit") })
        session.reset()
        assertTrue(session.compare().differences.isEmpty())
    }
}
