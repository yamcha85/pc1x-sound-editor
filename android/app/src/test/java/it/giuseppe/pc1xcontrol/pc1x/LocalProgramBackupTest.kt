package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class LocalProgramBackupTest {
    private fun syntheticFrame(): ByteArray {
        val line = File("src/test/resources/research-codec-vectors.tsv").readLines().first { it.startsWith("frame1\t") }
        return line.split('\t').last().chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    }

    @Test fun localBackupRoundTripsExactOriginalAndMarksUnknownContext() {
        val frame = syntheticFrame()
        val session = OfflineEditSession.open(frame)
        val encoded = LocalProgramBackup.encode(session, "synthetic local fixture")
        val record = LocalProgramBackup.parse(encoded)
        assertArrayEquals(frame, record.frame)
        assertEquals("Synthetic", record.programName)
        assertEquals("synthetic local fixture", record.source)
        assertEquals("UNKNOWN", record.model)
        assertEquals("UNKNOWN", record.sourceOs)
        assertEquals("UNKNOWN", record.sourceSlot)
        assertEquals("UNKNOWN", record.proposedDestinationSlot)
        assertEquals(64, record.sha256.length)
    }

    @Test fun rejectsUnsupportedSchemaMalformedFrameAndHashMismatch() {
        val source = JSONObject(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        source.put("schema_version", "99")
        assertFails { LocalProgramBackup.parse(source.toString()) }

        val wrongHash = JSONObject(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        wrongHash.getJSONObject("metadata").put("sha256", "0".repeat(64))
        assertFails { LocalProgramBackup.parse(wrongHash.toString()) }

        val badFrame = JSONObject(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        badFrame.put("original_frame_hex", "GG")
        assertFails { LocalProgramBackup.parse(badFrame.toString()) }
    }

    @Test fun rejectsUnknownEnvelopeAndMetadataFields() {
        val root = JSONObject(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        root.put("can_transmit", true)
        assertFails { LocalProgramBackup.parse(root.toString()) }
    }

    private fun assertFails(block: () -> Unit) {
        try { block(); fail("Invalid local backup accepted") } catch (_: IllegalArgumentException) { }
    }
}
