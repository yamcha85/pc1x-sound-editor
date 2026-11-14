package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; individual PC1X field meanings remain unverified. */
internal object ResearchMultiFieldProbe {
    const val GENERATED_SHA256 = "00039c5513fd69f0d3bcd3b2bb5babeb3175d03e2b6150f1311b368d83cd0d47"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[415].toInt() and 0xFF) == 45 && source[475] == 0.toByte() && source[476] == 0.toByte())
        require((original[499].toInt() and 0xFF) == 5 && original[568] == 0.toByte() && original[569] == 0.toByte())
        val candidate = original.copyOf()
        // Values taken from three independently observed PC2 editor variations.
        // Only these decoded fields change in this exact PC1X Program frame.
        candidate[499] = 6
        candidate[568] = 10
        candidate[569] = 1
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[415].toInt() and 0xFF) == 53 && decoded[475] == 10.toByte() && decoded[476] == 2.toByte())
        val allowed = setOf(415, 475, 476)
        require(decoded.indices.all { it in allowed || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated multifield probe hash mismatch" }
        candidate
    }
}
