package it.giuseppe.pc1xcontrol.pc1x

import android.os.Handler
import android.os.Looper
import kotlin.math.roundToLong
import kotlin.random.Random

enum class ArpPattern { UP, DOWN, UP_DOWN, RANDOM }
enum class ArpDivision(val beats: Int, val label: String) {
    QUARTER(1, "1/4"), EIGHTH(2, "1/8"), SIXTEENTH(4, "1/16"), TRIPLET(3, "1/8T")
}

internal fun arpeggiatorStepIntervalMs(bpm: Int, division: ArpDivision): Long =
    (60_000.0 / bpm.coerceIn(30, 300) / division.beats).roundToLong().coerceAtLeast(1)

data class ArpPreset(
    val name: String,
    val bpm: Int,
    val division: ArpDivision,
    val pattern: ArpPattern,
    val octaves: Int,
    val gate: Int,
    val latch: Boolean = true,
)

/** Performance-oriented starting points inspired by modern synth/workstation grooves. */
object ArpPresets {
    val museStyles = listOf(
        ArpPreset("Muse · New Born Pulse", 136, ArpDivision.SIXTEENTH, ArpPattern.UP, 2, 55),
        ArpPreset("Muse · Starlight Drive", 122, ArpDivision.EIGHTH, ArpPattern.UP_DOWN, 1, 68),
        ArpPreset("Muse · Uprising Motion", 128, ArpDivision.SIXTEENTH, ArpPattern.UP, 2, 48),
        ArpPreset("Muse · Time Is Running Out", 120, ArpDivision.EIGHTH, ArpPattern.DOWN, 1, 58),
    )
}

internal data class ArpeggiatorStep(val note: Int, val velocity: Int)

/** Builds octave-expanded notes without folding invalid high notes onto MIDI note 127. */
internal fun buildArpeggiatorSteps(notes: Map<Int, Int>, octaves: Int): List<ArpeggiatorStep> = buildList {
    val sorted = notes.keys.sorted()
    repeat(octaves.coerceIn(1, 3)) { octave ->
        sorted.forEach { baseNote ->
            val outputNote = baseNote + octave * 12
            if (outputNote in 0..127) add(ArpeggiatorStep(outputNote, notes[baseNote] ?: 100))
        }
    }
}

internal fun arpeggiatorIndex(pattern: ArpPattern, step: Int, noteCount: Int): Int {
    require(noteCount > 0)
    return when (pattern) {
        ArpPattern.UP -> step % noteCount
        ArpPattern.DOWN -> noteCount - 1 - (step % noteCount)
        ArpPattern.UP_DOWN -> {
            if (noteCount == 1) 0 else {
                val span = noteCount * 2 - 2
                val folded = step % span
                if (folded < noteCount) folded else span - folded
            }
        }
        ArpPattern.RANDOM -> Random.nextInt(noteCount)
    }
}

/** Tracks physical keys separately from latched notes so a new chord replaces the previous latch. */
internal class ArpeggiatorNotePool {
    private val pressed = linkedMapOf<Int, Int>()
    private val held = linkedMapOf<Int, Int>()

    /** Returns true when this Note On starts a new latched chord. */
    fun noteOn(note: Int, velocity: Int, latch: Boolean): Boolean {
        val replacesLatch = latch && pressed.isEmpty() && held.isNotEmpty()
        if (replacesLatch) held.clear()
        pressed[note] = velocity
        held[note] = velocity
        return replacesLatch
    }

    fun noteOff(note: Int, latch: Boolean) {
        pressed.remove(note)
        if (!latch) held.remove(note)
    }

    fun snapshot(): Map<Int, Int> = held.toMap()
    fun isEmpty(): Boolean = held.isEmpty()

    fun clear() {
        pressed.clear()
        held.clear()
    }
}

/** MIDI note arpeggiator. It only consumes incoming Note On/Off messages and emits raw MIDI. */
class ArpeggiatorEngine(private val send: (ByteArray) -> Result<Unit>) {
    private val handler = Handler(Looper.getMainLooper())
    private val notePool = ArpeggiatorNotePool()
    private data class ActiveVoice(val channel: Int, val note: Int)
    private var activeVoice: ActiveVoice? = null
    private var tickTask: Runnable? = null
    private var gateTask: Runnable? = null
    private var running = false
    private var index = 0
    private var channel = 1
    private var bpm = 120
    private var division = ArpDivision.EIGHTH
    private var pattern = ArpPattern.UP
    private var octaveCount = 1
    private var gatePercent = 70
    private var latch = true

    @Synchronized fun configure(channel: Int, bpm: Int, division: ArpDivision, pattern: ArpPattern, octaves: Int, gate: Int = 70, latch: Boolean = true) {
        this.channel = channel.coerceIn(1, 16)
        this.bpm = bpm.coerceIn(30, 300)
        this.division = division
        this.pattern = pattern
        this.octaveCount = octaves.coerceIn(1, 3)
        this.gatePercent = gate.coerceIn(10, 100)
        this.latch = latch
        index = 0
    }

    @Synchronized fun start() {
        if (running) return
        running = true
        index = 0
        // Do not start the clock until the first Note On. Otherwise that first
        // step can be followed almost immediately by a stale scheduled tick.
        if (!notePool.isEmpty()) startSequenceLocked()
    }

    @Synchronized fun stop() {
        val cleanupChannels = buildSet {
            add(channel)
            activeVoice?.let { add(it.channel) }
        }
        running = false
        cancelTickLocked()
        cancelGateLocked()
        stopActiveVoiceLocked()
        cleanupChannels.forEach(::sendAllNotesOff)
        notePool.clear()
        index = 0
    }

    @Synchronized fun clear() = stop()

    @Synchronized fun isRunning(): Boolean = running

    @Synchronized fun setOutputChannel(channel: Int) {
        this.channel = channel.coerceIn(1, 16)
    }

    @Synchronized fun onMidiMessage(bytes: ByteArray) {
        if (bytes.size < 2) return
        val status = bytes[0].toInt() and 0xFF
        val type = status and 0xF0
        if (type != 0x90 && type != 0x80) return
        val note = bytes[1].toInt() and 0x7F
        val velocity = if (bytes.size > 2) bytes[2].toInt() and 0x7F else 0
        val noteOn = type == 0x90 && velocity > 0
        val replacedLatch = if (noteOn) {
            notePool.noteOn(note, velocity, latch)
        } else {
            notePool.noteOff(note, latch)
            false
        }

        if (!running) return
        if (notePool.isEmpty()) {
            cancelTickLocked()
            cancelGateLocked()
            stopActiveVoiceLocked()
            index = 0
        } else if (replacedLatch || (noteOn && index == 0 && activeVoice == null)) {
            startSequenceLocked()
        }
    }

    private fun startSequenceLocked() {
        cancelTickLocked()
        cancelGateLocked()
        stopActiveVoiceLocked()
        index = 0
        stepLocked()
        scheduleNextLocked()
    }

    private fun scheduleNextLocked() {
        val interval = arpeggiatorStepIntervalMs(bpm, division)
        lateinit var task: Runnable
        task = Runnable {
            synchronized(this) {
                // Ignore a callback that was already dequeued when a newer
                // sequence replaced it.
                if (tickTask !== task) return@synchronized
                tickTask = null
                if (running && !notePool.isEmpty()) {
                    stepLocked()
                    scheduleNextLocked()
                }
            }
        }
        tickTask = task
        handler.postDelayed(task, interval)
    }

    private fun stepLocked() {
        cancelGateLocked()
        stopActiveVoiceLocked()
        val steps = buildArpeggiatorSteps(notePool.snapshot(), octaveCount)
        if (steps.isEmpty()) return
        val nextIndex = arpeggiatorIndex(pattern, index, steps.size)
        val step = steps[nextIndex]
        val voice = ActiveVoice(channel, step.note)
        sendNoteOn(voice.channel, voice.note, step.velocity)
        activeVoice = voice
        val interval = arpeggiatorStepIntervalMs(bpm, division)
        val gateDuration = (interval * gatePercent / 100.0).roundToLong().coerceAtLeast(1)
        lateinit var task: Runnable
        task = Runnable {
            synchronized(this) {
                if (gateTask !== task) return@synchronized
                if (activeVoice == voice) {
                    sendNoteOff(voice.channel, voice.note)
                    activeVoice = null
                }
                gateTask = null
            }
        }
        gateTask = task
        handler.postDelayed(task, gateDuration)
        index += 1
    }

    private fun cancelTickLocked() {
        tickTask?.let(handler::removeCallbacks)
        tickTask = null
    }

    private fun cancelGateLocked() {
        gateTask?.let(handler::removeCallbacks)
        gateTask = null
    }

    private fun stopActiveVoiceLocked() {
        activeVoice?.let { sendNoteOff(it.channel, it.note) }
        activeVoice = null
    }

    private fun sendNoteOn(channel: Int, note: Int, velocity: Int) {
        send(byteArrayOf((0x90 or (channel - 1)).toByte(), note.toByte(), velocity.coerceIn(1, 127).toByte()))
    }

    private fun sendNoteOff(channel: Int, note: Int) {
        send(byteArrayOf((0x80 or (channel - 1)).toByte(), note.toByte(), 0))
    }

    private fun sendAllNotesOff(channel: Int) {
        send(byteArrayOf((0xB0 or (channel - 1)).toByte(), 123, 0))
    }
}
