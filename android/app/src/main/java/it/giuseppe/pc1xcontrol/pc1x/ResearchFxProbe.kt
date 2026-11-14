package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One bounded User 001 experiment; this is not a general PC1X Program serializer. */
internal object ResearchFxProbe {
    const val GENERATED_SHA256 = "fb930b8bc852b6f21de2cd68c00d8cfa4f4e72d6a4af3ec940c396fce349a897"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        require((original[94].toInt() and 0xFF) == 0x39) { "Unexpected baseline FX byte" }
        val candidate = original.copyOf()
        // Observed body offset 60 changes from 0x0E to 0x10. In this exact packed frame,
        // that changes only encoded byte 94. Other body bytes are preserved.
        candidate[94] = 0x41
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate)) {
            "Generated Program shape differs from the observed User 001 frame"
        }
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        require(ExperimentalProgramBodyDecoder.decode(candidate)?.get(60) == 0x10.toByte()) {
            "Generated FX field did not decode as expected"
        }
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated probe hash mismatch" }
        candidate
    }
}
