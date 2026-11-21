package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import java.security.MessageDigest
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

    @Test fun rejectsDuplicateKeysInvalidChecksumAndOversizedEnvelope() {
        val encoded = LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame()))
        val duplicate = encoded.replaceFirst(
            "\"schema_version\": \"pc1x-local-program-backup/1\",",
            "\"schema_version\": \"pc1x-local-program-backup/1\", \"schema_version\": \"pc1x-local-program-backup/1\",",
        )
        assertFails { LocalProgramBackup.parse(duplicate) }
        assertFails { LocalProgramBackup.parse(" ".repeat(12_001)) }

        val corrupt = JSONObject(encoded)
        val frame = corrupt.getString("original_frame_hex").chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        frame[frame.lastIndex - 1] = (frame[frame.lastIndex - 1].toInt() xor 1).toByte()
        corrupt.put("original_frame_hex", frame.joinToString("") { "%02x".format(it.toInt() and 0xff) })
        corrupt.getJSONObject("metadata").put("sha256", MessageDigest.getInstance("SHA-256").digest(frame).joinToString("") { "%02x".format(it.toInt() and 0xff) })
        assertFails { LocalProgramBackup.parse(corrupt.toString()) }
    }

    @Test fun mismatchAndUnknownContextBlockRestorationWithoutChangingBackup() {
        val root = JSONObject(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        val metadata = root.getJSONObject("metadata")
        metadata.put("model", "Kurzweil PC2")
        metadata.put("source_os", "2.02")
        metadata.put("proposed_destination_slot", "User 003")
        val record = LocalProgramBackup.parse(root.toString())
        val before = record.frame.copyOf()
        val findings = LocalProgramBackup.preflight(record, "Kurzweil PC1X", "1.01")
        assertTrue(findings.any { it.contains("model does not match") })
        assertTrue(findings.any { it.contains("OS does not match") })
        assertTrue(findings.any { it.contains("Restore is unavailable") })
        assertArrayEquals(before, record.frame)

        val unknown = LocalProgramBackup.parse(LocalProgramBackup.encode(OfflineEditSession.open(syntheticFrame())))
        assertTrue(LocalProgramBackup.preflight(unknown, "Kurzweil PC1X", "1.01").any { it.contains("model is unknown") })
    }

    private fun assertFails(block: () -> Unit) {
        try { block(); fail("Invalid local backup accepted") } catch (_: IllegalArgumentException) { }
    }
}
