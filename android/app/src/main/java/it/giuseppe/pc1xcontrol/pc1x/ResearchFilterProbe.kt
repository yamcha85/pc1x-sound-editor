package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; PC1X filter semantics are unverified. */
internal object ResearchFilterProbe {
    const val GENERATED_SHA256 = "a14beadf0e452be89a48e05b9e92f56495b92468cef5d84d87f2dcc9789de11d"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[474].toInt() and 0xFF) == 0xF4)
        require((original[567].toInt() and 0xFF) == 0x68)
        val candidate = original.copyOf()
        // PC2 evidence associates body 474 with layer 1 filter coarse frequency.
        // In this exact PC1X frame F4 -> F5 changes encoded byte 567 and the sum.
        candidate[567] = 0x6A
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[474].toInt() and 0xFF) == 0xF5)
        require(decoded.indices.all { it == 474 || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated filter probe hash mismatch" }
        candidate
    }
}
