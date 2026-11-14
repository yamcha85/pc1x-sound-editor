package it.giuseppe.pc1xcontrol.midi

/**
 * Splits an arbitrary MIDI byte stream into messages. Android MidiReceiver callbacks are not
 * guaranteed to align with MIDI messages, so parser state is deliberately retained across calls.
 */
class MidiStreamParser(
    private val onMessage: (ByteArray) -> Unit,
    private val maxSysExBytes: Int = DEFAULT_MAX_SYSEX_BYTES,
) {
    private var runningStatus: Int? = null
    private var currentStatus: Int? = null
    private val data = mutableListOf<Int>()
    private var inSysEx = false
    private var discardingOversizedSysEx = false
    private val sysEx = mutableListOf<Int>()

    init {
        require(maxSysExBytes >= 2) { "SysEx limit must include at least F0 and F7" }
    }

    fun accept(source: ByteArray, offset: Int = 0, count: Int = source.size - offset) {
        for (index in offset until offset + count) acceptByte(source[index].toInt() and 0xFF)
    }

    fun reset() {
        runningStatus = null
        currentStatus = null
        data.clear()
        inSysEx = false
        discardingOversizedSysEx = false
        sysEx.clear()
    }

    private fun acceptByte(value: Int) {
        // Realtime messages can appear anywhere, including inside SysEx.
        if (value in 0xF8..0xFF) {
            emit(listOf(value))
            return
        }

        if (inSysEx) {
            if (discardingOversizedSysEx) {
                if (value == 0xF7) {
                    inSysEx = false
                    discardingOversizedSysEx = false
                }
                return
            }
            if (sysEx.size >= maxSysExBytes) {
                sysEx.clear()
                discardingOversizedSysEx = value != 0xF7
                inSysEx = value != 0xF7
                return
            }
            sysEx += value
            if (value == 0xF7) {
                emit(sysEx)
                sysEx.clear()
                inSysEx = false
            }
            return
        }

        if (value == 0xF0) {
            currentStatus = null
            runningStatus = null
            data.clear()
            inSysEx = true
            sysEx += value
            return
        }

        if (value >= 0x80) {
            data.clear()
            currentStatus = value
            runningStatus = if (value < 0xF0) value else null
            if (messageLength(value) == 1) finishCurrent()
            return
        }

        val status = currentStatus ?: runningStatus ?: run {
            emit(listOf(value))
            return
        }
        currentStatus = status
        data += value
        if (data.size == messageLength(status) - 1) finishCurrent()
    }

    private fun finishCurrent() {
        val status = currentStatus ?: return
        emit(listOf(status) + data)
        data.clear()
        currentStatus = if (status < 0xF0) runningStatus else null
    }

    private fun emit(values: List<Int>) {
        onMessage(ByteArray(values.size) { values[it].toByte() })
    }

    private fun messageLength(status: Int): Int = when {
        status < 0x80 -> 1
        status < 0xF0 && (status and 0xF0) in setOf(0xC0, 0xD0) -> 2
        status < 0xF0 -> 3
        status == 0xF1 || status == 0xF3 -> 2
        status == 0xF2 -> 3
        else -> 1
    }

    companion object {
        const val DEFAULT_MAX_SYSEX_BYTES = 4 * 1024 * 1024
    }
}
