package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One bounded User 001 layer-source experiment; not a general Program serializer. */
internal object ResearchKeymapProbe {
    const val GENERATED_SHA256 = "e0e5e021e428c035a88b80452d1b9d3b2172923d89e2c85a313db030800c1626"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require((source[452].toInt() and 0xFF) == 0 && (source[453].toInt() and 0xFF) == 174)
        require(source.copyOfRange(916, 918).contentEquals(byteArrayOf(0, 177.toByte())))
        require((original[543].toInt() and 0xFF) == 0x5C)
        val candidate = original.copyOf()
        // Layer 1 keymap ID 174 -> 177, copied from layer 3 of this exact Program.
        // In the observed packed frame this changes only byte 543 before the trailer.
        candidate[543] = 0x62
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require((decoded[452].toInt() and 0xFF) == 0 && (decoded[453].toInt() and 0xFF) == 177)
        require(decoded.indices.all { it == 453 || decoded[it] == source[it] }) {
            "Unexpected decoded Program change"
        }
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated keymap probe hash mismatch" }
        candidate
    }
}
