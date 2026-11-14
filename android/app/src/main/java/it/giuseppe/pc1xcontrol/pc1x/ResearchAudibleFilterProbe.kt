package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; PC1X filter semantics are unverified. */
internal object ResearchAudibleFilterProbe {
    const val GENERATED_SHA256 = "ee43422a839917bbbc5a23136abfb0901e26998fb19ab54f7097e66ad8ec6566"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[474].toInt() and 0xFF) == 0xF4)
        require((original[566].toInt() and 0xFF) == 0x0B && (original[567].toInt() and 0xFF) == 0x68)
        val candidate = original.copyOf()
        // PC2 evidence associates body 474 with layer 1 filter coarse frequency.
        // Isolated F4 -> 00 changes only body 474; the reference meaning is PC2-only.
        candidate[566] = 0x08
        candidate[567] = 0x00
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[474].toInt() and 0xFF) == 0x00)
        require(decoded.indices.all { it == 474 || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated isolated filter probe hash mismatch" }
        candidate
    }
}
