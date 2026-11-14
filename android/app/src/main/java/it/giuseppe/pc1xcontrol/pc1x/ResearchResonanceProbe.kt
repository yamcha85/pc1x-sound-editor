package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; PC1X resonance semantics remain unverified. */
internal object ResearchResonanceProbe {
    const val GENERATED_SHA256 = "e72076f682e59919c92c6f93a66e39046c246418b0875eb029bce0639a9367cd"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[490].toInt() and 0xFF) == 0xEC)
        require((original[586].toInt() and 0xFF) == 0x00)
        val candidate = original.copyOf()
        // PC2 editor evidence associates body 490 with layer 1 resonance.
        // In this exact PC1X frame EC -> ED changes encoded byte 586 and the sum.
        candidate[586] = 0x40
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[490].toInt() and 0xFF) == 0xED)
        require(decoded.indices.all { it == 490 || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated resonance probe hash mismatch" }
        candidate
    }
}
