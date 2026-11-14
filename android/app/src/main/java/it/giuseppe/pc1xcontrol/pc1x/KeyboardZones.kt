package it.giuseppe.pc1xcontrol.pc1x

enum class ZoneMode(val label: String) {
    DIRECT("DIRECT"),
    ARPEGGIATOR("ARP"),
    MUTED("MUTED"),
}

enum class RangeLearnPhase { INACTIVE, WAITING_LOW, WAITING_HIGH, COMPLETE }

data class RangeLearnState(
    val zoneId: Int? = null,
    val phase: RangeLearnPhase = RangeLearnPhase.INACTIVE,
    val firstNote: Int? = null,
    val lowNote: Int? = null,
    val highNote: Int? = null,
)

/** Captures two physical key presses and turns them into an ordered MIDI key range. */
class KeyboardRangeLearner(private val onStateChanged: (RangeLearnState) -> Unit = {}) {
    var state: RangeLearnState = RangeLearnState()
        private set

    fun begin(zoneId: Int) {
        require(zoneId in 1..4)
        update(RangeLearnState(zoneId = zoneId, phase = RangeLearnPhase.WAITING_LOW))
    }

    fun cancel() = update(RangeLearnState())

    /** Returns true when a note message belongs to the learn gesture and must not be routed. */
    fun onMidiMessage(bytes: ByteArray): Boolean {
        if (state.phase != RangeLearnPhase.WAITING_LOW && state.phase != RangeLearnPhase.WAITING_HIGH) return false
        if (bytes.size < 2) return false
        val type = bytes[0].toInt() and 0xF0
        if (type != 0x80 && type != 0x90) return false
        val velocity = if (bytes.size > 2) bytes[2].toInt() and 0x7F else 0
        if (type == 0x90 && velocity > 0) {
            val note = bytes[1].toInt() and 0x7F
            if (state.phase == RangeLearnPhase.WAITING_LOW) {
                update(state.copy(phase = RangeLearnPhase.WAITING_HIGH, firstNote = note))
            } else {
                val first = requireNotNull(state.firstNote)
                update(
                    state.copy(
                        phase = RangeLearnPhase.COMPLETE,
                        lowNote = minOf(first, note),
                        highNote = maxOf(first, note),
                    ),
                )
            }
        }
        return true
    }

    private fun update(newState: RangeLearnState) {
        state = newState
        onStateChanged(newState)
    }
}

data class KeyboardZone(
    val id: Int,
    val name: String,
    val enabled: Boolean,
    val lowNote: Int,
    val highNote: Int,
    val transpose: Int,
    val channel: Int,
    val bankMsb: Int = 0,
    val bankLsb: Int = 0,
    val program: Int,
    val mode: ZoneMode = ZoneMode.DIRECT,
) {
    init {
        require(id in 1..4)
        require(lowNote in 0..127 && highNote in lowNote..127)
        require(transpose in -48..48)
        require(channel in 1..16)
        require(program in 0..127)
    }
}

object ZoneTemplates {
    fun fullKeyboard() = listOf(
        KeyboardZone(1, "MAIN", true, 21, 108, 0, 1, program = 0),
        KeyboardZone(2, "LAYER", false, 21, 108, 0, 2, program = 64),
        KeyboardZone(3, "LOWER", false, 21, 59, 0, 3, program = 33),
        KeyboardZone(4, "ARP", false, 60, 108, 0, 4, program = 80),
    )

    fun twoWaySplit() = listOf(
        KeyboardZone(1, "LOWER", true, 21, 59, 0, 1, program = 33),
        KeyboardZone(2, "UPPER", true, 60, 108, 0, 2, program = 0),
        KeyboardZone(3, "LAYER", false, 60, 108, 0, 3, program = 64),
        KeyboardZone(4, "ARP", false, 60, 108, 0, 4, program = 80),
    )

    fun threeWaySplit() = listOf(
        KeyboardZone(1, "BASS", true, 21, 47, 0, 1, program = 33),
        KeyboardZone(2, "MAIN", true, 48, 83, 0, 2, program = 0),
        KeyboardZone(3, "LEAD", true, 84, 108, -12, 3, program = 80),
        KeyboardZone(4, "LAYER", false, 48, 108, 0, 4, program = 64),
    )

    /** Left-hand arpeggio and independently playable right-hand lead. */
    fun arpLeftLeadRight() = listOf(
        KeyboardZone(1, "ARP LEFT", true, 21, 47, 0, 1, program = 84, mode = ZoneMode.ARPEGGIATOR),
        KeyboardZone(2, "LEAD RIGHT", true, 48, 108, 0, 2, program = 80, mode = ZoneMode.DIRECT),
        KeyboardZone(3, "RIGHT LAYER", false, 48, 108, 0, 3, program = 64),
        KeyboardZone(4, "SPARE", false, 21, 108, 0, 4, program = 0),
    )
}

fun midiNoteName(note: Int): String {
    val names = arrayOf("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
    return "${names[note.coerceIn(0, 127) % 12]}${note.coerceIn(0, 127) / 12 - 1}"
}

/** Routes incoming notes either directly to a zone output or into the app arpeggiator. */
class KeyboardZoneRouter(
    private val send: (ByteArray) -> Result<Unit>,
    private val sendToArpeggiator: (ByteArray) -> Unit = {},
) {
    private data class RoutedNote(val mode: ZoneMode, val channel: Int, val note: Int)
    private val active = mutableMapOf<Pair<Int, Int>, List<RoutedNote>>()
    @Volatile private var zones: List<KeyboardZone> = ZoneTemplates.fullKeyboard()
    @Volatile private var running = false

    @Synchronized fun start(newZones: List<KeyboardZone>) {
        stop()
        zones = newZones
        running = true
    }

    @Synchronized fun stop() {
        active.values.flatten().forEach(::routeNoteOff)
        active.clear()
        zones.filter { it.enabled && it.mode != ZoneMode.MUTED }.map { it.channel }.distinct().forEach { channel ->
            send(byteArrayOf((0xB0 or (channel - 1)).toByte(), 123, 0))
        }
        running = false
    }

    @Synchronized fun isRunning() = running

    @Synchronized fun onMidiMessage(bytes: ByteArray) {
        if (!running || bytes.size < 2) return
        val status = bytes[0].toInt() and 0xFF
        val type = status and 0xF0
        val inputChannel = (status and 0x0F) + 1
        when (type) {
            0x80, 0x90 -> {
                if (bytes.size < 3) return
                val inputNote = bytes[1].toInt() and 0x7F
                val velocity = bytes[2].toInt() and 0x7F
                val key = inputChannel to inputNote
                if (type == 0x90 && velocity > 0) {
                    val routed = zones.filter {
                        it.enabled && it.mode != ZoneMode.MUTED && inputNote in it.lowNote..it.highNote
                    }.mapNotNull { zone ->
                        val outputNote = inputNote + zone.transpose
                        outputNote.takeIf { it in 0..127 }?.let { RoutedNote(zone.mode, zone.channel, it) }
                    }
                    active.remove(key)?.forEach(::routeNoteOff)
                    active[key] = routed
                    routed.forEach { routeNoteOn(it, velocity) }
                } else {
                    active.remove(key)?.forEach(::routeNoteOff)
                }
            }
            0xB0, 0xE0, 0xD0 -> zones.filter { it.enabled && it.mode != ZoneMode.MUTED }.map { it.channel }.distinct().forEach { outputChannel ->
                val routed = bytes.copyOf()
                routed[0] = (type or (outputChannel - 1)).toByte()
                send(routed)
            }
        }
    }

    private fun routeNoteOn(routed: RoutedNote, velocity: Int) {
        val bytes = byteArrayOf(
            (0x90 or (routed.channel - 1)).toByte(),
            routed.note.toByte(),
            velocity.toByte(),
        )
        if (routed.mode == ZoneMode.ARPEGGIATOR) sendToArpeggiator(bytes) else send(bytes)
    }

    private fun routeNoteOff(routed: RoutedNote) {
        val bytes = byteArrayOf(
            (0x80 or (routed.channel - 1)).toByte(),
            routed.note.toByte(),
            0,
        )
        if (routed.mode == ZoneMode.ARPEGGIATOR) sendToArpeggiator(bytes) else send(bytes)
    }

}
