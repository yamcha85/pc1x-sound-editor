package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; PC1X Amp semantics are not yet verified. */
internal object ResearchAmpProbe {
    const val GENERATED_SHA256 = "ccc892e23c6acec069f984ee6de60858f707b1dc7236d46589d8e78d16c2529f"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[506].toInt() and 0xFF) == 6)
        require((original[604].toInt() and 0xFF) == 0x60)
        val candidate = original.copyOf()
        // PC2 editor evidence suggests body 506 is layer 1 Amp; this is unproven on PC1X.
        // In this exact frame, 6 -> 5 changes encoded byte 604 and the candidate sum.
        candidate[604] = 0x50
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[506].toInt() and 0xFF) == 5)
        require(decoded.indices.all { it == 506 || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated Amp probe hash mismatch" }
        candidate
    }
}
