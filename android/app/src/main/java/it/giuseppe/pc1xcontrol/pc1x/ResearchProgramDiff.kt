package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/**
 * Raw decoded-body comparison of two already valid observed Program frames.
 * No export, MIDI, editing or interpretation of PC1X audio parameters.
 */
internal object ResearchProgramDiff {
    data class ByteDifference(
        val bodyOffset: Int,
        val layer: Int?,
        val layerRelativeOffset: Int?,
        val before: Int,
        val after: Int,
        val evidence: String = "RAW_DIFFERENCE_ONLY"
    )

    data class Report(
        val programName: String,
        val bodyBytes: Int,
        val layers: Int,
        val originalSha256: String,
        val candidateSha256: String,
        val differences: List<ByteDifference>,
        val soundValidatedOnPc1x: Boolean = false,
        val editingAuthorized: Boolean = false
    )

    fun compare(originalFrame: ByteArray, candidateFrame: ByteArray): Report {
        val a = ResearchProgramCodec.parseObservedFrame(originalFrame)
        val b = ResearchProgramCodec.parseObservedFrame(candidateFrame)
        require(a.decodedBody.size == b.decodedBody.size) { "Different body sizes" }
        // Different headers might identify different objects; do not compare them as one Program.
        require(a.prefix.contentEquals(b.prefix)) { "Different Program headers or metadata" }
        val deltas = a.decodedBody.indices.mapNotNull { offset ->
            val before = a.decodedBody[offset].toInt() and 255
            val after = b.decodedBody[offset].toInt() and 255
            if (before == after) null else {
                val relative = offset - 290
                ByteDifference(
                    bodyOffset = offset,
                    layer = if (relative >= 0) relative / 232 + 1 else null,
                    layerRelativeOffset = if (relative >= 0) relative % 232 else null,
                    before = before, after = after
                )
            }
        }
        return Report(
            programName = a.decoded.name.orEmpty(),
            bodyBytes = a.decodedBody.size,
            layers = a.decoded.layers.size,
            originalSha256 = digest(originalFrame),
            candidateSha256 = digest(candidateFrame),
            differences = deltas
        )
    }

    private fun digest(bytes: ByteArray) = MessageDigest.getInstance("SHA-256")
        .digest(bytes).joinToString("") { "%02x".format(it) }
}
