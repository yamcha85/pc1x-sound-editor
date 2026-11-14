package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** One hash-locked User 001 experiment; individual PC1X field meanings remain unverified. */
internal object ResearchAudibleBatchProbe {
    const val GENERATED_SHA256 = "846e790beaffe5f9d4ac102d7c9428cdf1b50a9f161ac1a2e826a0ef7fa936fa"

    fun generate(original: ByteArray): Result<ByteArray> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        val source = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        val changes = mapOf(414 to (100 to 99), 419 to (26 to 27), 474 to (244 to 0), 477 to (78 to 77),
            479 to (211 to 212), 481 to (0 to 1), 482 to (100 to 99), 490 to (236 to 0))
        require(changes.all { (offset, values) -> (source[offset].toInt() and 0xFF) == values.first })
        val candidate = original.copyOf()
        // Exact packed-byte changes independently calculated from the locked baseline.
        mapOf(498 to 24, 499 to 101, 504 to 27, 566 to 8, 567 to 0, 571 to 47, 573 to 32,
            575 to 2, 576 to 99, 585 to 0).forEach { (offset, value) -> candidate[offset] = value.toByte() }
        val report = requireNotNull(ExperimentalProgramInspector.inspect(candidate))
        candidate[candidate.size - 2] = (candidate
            .copyOfRange(report.nameTerminatorOffset + 2, candidate.size - 2)
            .sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        val decoded = requireNotNull(ExperimentalProgramBodyDecoder.decode(candidate))
        require(changes.all { (offset, values) -> (decoded[offset].toInt() and 0xFF) == values.second })
        require(decoded.indices.all { it in changes || decoded[it] == source[it] })
        val hash = MessageDigest.getInstance("SHA-256").digest(candidate)
            .joinToString("") { "%02x".format(it) }
        require(hash == GENERATED_SHA256) { "Generated audible-batch probe hash mismatch" }
        candidate
    }
}
