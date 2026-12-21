package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** In-memory research preview. There are no permitted edits and no export or MIDI API. */
class OfflineEditSession private constructor(input: ByteArray, observed: ResearchProgramCodec.ObservedFrame) {
    data class Difference(val frameOffset: Int, val before: Int, val after: Int)
    data class Preview(val program: ResearchProgramCodec.Decoded, val differences: List<Difference>, val checksumMatches: Boolean)
    data class CandidateRawBytes(val bodyOffsets: List<Int>, val bytes: List<Int>)

    private val original = input.copyOf()
    private val originalBody = observed.decodedBody.copyOf()
    val program: ResearchProgramCodec.Decoded = observed.decoded
    private var draft = input.copyOf()
    val sizeBytes: Int get() = original.size

    /**
     * Reads the original body only at the catalog's declared candidate coordinates.
     * Returns null for absent layers or any catalog coordinate/width mismatch.
     */
    internal fun candidateRawBytes(candidate: ParameterCandidate, layerNumber: Int): CandidateRawBytes? {
        if (!program.checksumValidated || layerNumber !in 1..program.layers.size) return null
        if (candidate.relativeOffset !in 0..231 || candidate.width !in 1..2) return null
        val layer = program.layers.getOrNull(layerNumber - 1) ?: return null
        if (layer.number != layerNumber) return null

        val base = 290 + (layerNumber - 1) * 232
        val declared = candidate.offsets.getOrNull(layerNumber - 1) ?: return null
        val expected = (0 until candidate.width).map { base + candidate.relativeOffset + it }
        // The registry can repeat a projected coordinate; repeated addresses are
        // read once and are not treated as additional bytes of the candidate.
        if (declared.distinct() != expected || declared.any { it !in expected } ||
            expected.any { it !in base until base + 232 || it !in originalBody.indices }) {
            return null
        }
        return CandidateRawBytes(expected.toList(), expected.map { originalBody[it].toInt() and 0xff })
    }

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
            return OfflineEditSession(snapshot, ResearchProgramCodec.parseObservedFrame(snapshot))
        }
    }
}
