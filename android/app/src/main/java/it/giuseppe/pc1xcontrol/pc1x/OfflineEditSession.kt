package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** In-memory research preview. There are no permitted edits and no export or MIDI API. */
class OfflineEditSession private constructor(input: ByteArray, val program: ResearchProgramCodec.Decoded) {
    data class Difference(val frameOffset: Int, val before: Int, val after: Int)
    data class Preview(val program: ResearchProgramCodec.Decoded, val differences: List<Difference>, val checksumMatches: Boolean)

    private val original = input.copyOf()
    private var draft = input.copyOf()
    val sizeBytes: Int get() = original.size

    /** Byte offsets here refer to the packed frame, not decoded sound parameter offsets. */
    fun compare(): Preview {
        val differences = original.indices.mapNotNull { i ->
            val before = original[i].toInt() and 255
            val after = draft[i].toInt() and 255
            if (before == after) null else Difference(i, before, after)
        }
        val decoded = ResearchProgramCodec.frame(draft)
        return Preview(decoded, differences, decoded.checksumValidated)
    }

    fun undo(): Boolean = false // No edits are permitted in this milestone.
    fun reset() { draft = original.copyOf() }
    internal fun originalDigest(): ByteArray = MessageDigest.getInstance("SHA-256").digest(original)
    internal fun draftDigest(): ByteArray = MessageDigest.getInstance("SHA-256").digest(draft)
    /** A defensive copy for a user-requested local backup; never the draft and never transmitted. */
    internal fun originalBytesForLocalBackup(): ByteArray = original.copyOf()

    companion object {
        fun open(input: ByteArray): OfflineEditSession {
            require(input.size in 17..ResearchProgramImport.MAX_BYTES) { "invalid frame length" }
            val snapshot = input.copyOf()
            return OfflineEditSession(snapshot, ResearchProgramCodec.frame(snapshot))
        }
    }
}
