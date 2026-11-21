package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONObject
import java.security.MessageDigest

/** Versioned, user-selected local backup envelope. It cannot edit or send a Program. */
internal object LocalProgramBackup {
    private const val SCHEMA = "pc1x-local-program-backup/1"
    private const val NOTICE = "Local backup of original bytes only; not an installable patch. Model, OS and slots are unknown unless separately documented."
    private const val MAX_FRAME_BYTES = ResearchProgramImport.MAX_BYTES
    private const val MAX_ENVELOPE_CHARS = 12_000

    data class Record(
        val programName: String,
        val source: String,
        val model: String,
        val sourceOs: String,
        val sourceSlot: String,
        val proposedDestinationSlot: String,
        val sha256: String,
        val frame: ByteArray,
    )

    fun encode(session: OfflineEditSession, source: String = "User-selected local file"): String {
        require(source.isNotBlank() && source.length <= 200)
        val original = session.originalBytesForLocalBackup()
        val decoded = ResearchProgramCodec.frame(original)
        val digest = sha256(original)
        return JSONObject().apply {
            put("schema_version", SCHEMA)
            put("notice", NOTICE)
            put("metadata", JSONObject().apply {
                put("source", source)
                put("model", "UNKNOWN")
                put("source_os", "UNKNOWN")
                put("program_name_from_frame", decoded.name ?: "UNKNOWN")
                put("source_slot", "UNKNOWN")
                put("proposed_destination_slot", "UNKNOWN")
                put("sha256", digest)
            })
            put("original_frame_hex", original.toHex())
        }.toString(2).also { require(it.length <= MAX_ENVELOPE_CHARS) }
    }

    fun parse(input: String): Record {
        require(input.length <= MAX_ENVELOPE_CHARS) { "backup too large" }
        val root = StrictProposalJson.parse(input)
        require(root.keys().asSequence().toSet() == setOf("schema_version", "notice", "metadata", "original_frame_hex")) { "unexpected backup fields" }
        require(root.getString("schema_version") == SCHEMA) { "unsupported backup version" }
        require(root.getString("notice") == NOTICE) { "invalid backup notice" }
        val metadata = root.getJSONObject("metadata")
        require(metadata.keys().asSequence().toSet() == setOf("source", "model", "source_os", "program_name_from_frame", "source_slot", "proposed_destination_slot", "sha256")) { "invalid backup metadata" }
        val frame = metadataFrame(root.getString("original_frame_hex"))
        val parsed = ResearchProgramCodec.frame(frame)
        val digest = sha256(frame)
        require(metadata.getString("sha256") == digest) { "backup hash mismatch" }
        require(metadata.getString("program_name_from_frame") == (parsed.name ?: "UNKNOWN")) { "Program name mismatch" }
        for (key in listOf("source", "model", "source_os", "source_slot", "proposed_destination_slot")) {
            require(metadata.getString(key).length <= 200) { "invalid metadata length" }
        }
        return Record(
            parsed.name ?: "UNKNOWN", metadata.getString("source"), metadata.getString("model"),
            metadata.getString("source_os"), metadata.getString("source_slot"),
            metadata.getString("proposed_destination_slot"), digest, frame,
        )
    }

    /** Compatibility preflight is informational only; no restore or MIDI writer exists. */
    fun preflight(record: Record, targetModel: String, targetOs: String): List<String> = buildList {
        if (record.model == "UNKNOWN") add("Source model is unknown")
        else if (record.model != targetModel) add("Source model does not match target model")
        if (record.sourceOs == "UNKNOWN") add("Source OS is unknown")
        else if (record.sourceOs != targetOs) add("Source OS does not match target OS")
        if (record.proposedDestinationSlot == "UNKNOWN") add("Destination slot is not selected")
        add("Restore is unavailable: no verified Program serializer or write path exists")
    }

    private fun metadataFrame(hex: String): ByteArray {
        require(hex.length in 34..MAX_FRAME_BYTES * 2 && hex.length % 2 == 0) { "invalid backup frame length" }
        require(hex.all { it in '0'..'9' || it in 'a'..'f' || it in 'A'..'F' }) { "invalid backup frame encoding" }
        val bytes = hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        ResearchProgramCodec.frame(bytes)
        return bytes
    }

    private fun ByteArray.toHex(): String = joinToString("") { "%02x".format(it.toInt() and 0xff) }
    private fun sha256(bytes: ByteArray): String = MessageDigest.getInstance("SHA-256")
        .digest(bytes).joinToString("") { "%02x".format(it.toInt() and 0xff) }
}
