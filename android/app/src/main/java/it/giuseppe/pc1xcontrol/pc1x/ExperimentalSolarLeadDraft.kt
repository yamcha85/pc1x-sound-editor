package it.giuseppe.pc1xcontrol.pc1x

/**
 * Offline-only construction of research drafts from one exact User 001 backup.
 * Values were each observed on this Program, but arbitrary combinations were not.
 * Never routes, exports or transmits a generated frame.
 */
internal object ExperimentalSolarLeadDraft {
    enum class Change(val offset: Int, val before: Int, val after: Int) {
        SOURCE_LAYER1_177(453, 174, 177),
        FILTER_STEP(474, 244, 245), FILTER_OCTAVE_CANDIDATE(474, 244, 0),
        FILTER_FINE(475, 0, 10), FILTER_KEY_TRACK(476, 0, 2),
        FILTER_VELOCITY_TRACK(477, 78, 77), FILTER_SOURCE1_DEPTH(479, 211, 212),
        FILTER_SOURCE2_MIN(481, 0, 1), FILTER_SOURCE2_MAX(482, 100, 99),
        RESONANCE_STEP(490, 236, 237), RESONANCE_ZERO_CANDIDATE(490, 236, 0),
        ENV2_ATTACK_LEVEL(414, 100, 99), ENV2_ATTACK_TIME(415, 45, 53),
        ENV2_RELEASE_TIME(419, 26, 27),
    }

    data class Draft(val frame: ByteArray, val changes: Set<Change>)

    fun create(original: ByteArray, requested: Set<Change>): Result<Draft> = runCatching {
        ResearchRestoreGuard.validate(original).getOrThrow()
        require(requested.map { it.offset }.distinct().size == requested.size) { "Conflicting values for the same field" }
        val body = requireNotNull(ExperimentalProgramBodyDecoder.decode(original))
        require(requested.all { (body[it.offset].toInt() and 0xff) == it.before }) { "Unexpected original field value" }
        val modified = body.copyOf()
        requested.forEach { modified[it.offset] = it.after.toByte() }
        val report = requireNotNull(ExperimentalProgramInspector.inspect(original))
        val payloadStart = report.nameTerminatorOffset + 2
        val payload = packSevenBit(modified)
        require(payload.size == original.size - payloadStart - 2) { "Unexpected packed length" }
        val result = original.copyOf()
        payload.copyInto(result, payloadStart)
        result[result.size - 2] = (payload.sumOf { it.toInt() and 0x7f } and 0x7f).toByte()
        require(ExperimentalProgramBodyDecoder.decode(result)?.contentEquals(modified) == true) { "Round trip failed" }
        require(result.copyOfRange(0, payloadStart).contentEquals(original.copyOfRange(0, payloadStart)))
        Draft(result, requested.toSet())
    }

    private fun packSevenBit(bytes: ByteArray): ByteArray {
        val result = ArrayList<Byte>((bytes.size * 8 + 6) / 7)
        var acc = 0
        var bits = 0
        for (byte in bytes) {
            acc = (acc shl 8) or (byte.toInt() and 0xff)
            bits += 8
            while (bits >= 7) {
                bits -= 7
                result.add(((acc shr bits) and 0x7f).toByte())
                acc = acc and ((1 shl bits) - 1)
            }
        }
        if (bits > 0) result.add(((acc shl (7 - bits)) and 0x7f).toByte())
        return result.toByteArray()
    }
}
