package it.giuseppe.pc1xcontrol.pc1x

import java.security.MessageDigest

/** Only the exact original dump captured from the research User 001 is eligible. */
object ResearchRestoreGuard {
    const val ORIGINAL_SHA256 = "44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893"
    const val OBSERVED_3S_SHA256 = "96d002a5250a6969e7064c0b55d674f70c46a93190e93fc2641027b7de839376"
    private val expectedHeader = byteArrayOf(0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A, 0x01, 0x02)

    fun validate(bytes: ByteArray): Result<Unit> = validateExact(bytes, ORIGINAL_SHA256)

    fun validateObserved3s(bytes: ByteArray): Result<Unit> = validateExact(bytes, OBSERVED_3S_SHA256)

    private fun validateExact(bytes: ByteArray, expectedSha256: String): Result<Unit> = runCatching {
        require(bytes.size == 1419 && bytes.copyOfRange(0, expectedHeader.size).contentEquals(expectedHeader)) {
            "Not an observed User 001 research dump"
        }
        require(bytes.last() == 0xF7.toByte()) { "Incomplete SysEx" }
        val actual = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        require(actual == expectedSha256) { "Research dump hash mismatch" }
    }
}
