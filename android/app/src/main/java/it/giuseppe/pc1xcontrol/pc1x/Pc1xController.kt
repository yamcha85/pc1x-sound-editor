package it.giuseppe.pc1xcontrol.pc1x

import android.os.Handler
import android.os.Looper
import it.giuseppe.pc1xcontrol.midi.AndroidMidiManager
import it.giuseppe.pc1xcontrol.midi.DecodedMidiMessage
import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

/** Kurzweil-facing API. UI code never constructs MIDI bytes directly. */
class Pc1xController(
    private val midi: AndroidMidiManager,
    context: Context,
) {
    private val performanceHandler = Handler(Looper.getMainLooper())
    private val performanceTasks = mutableListOf<Runnable>()
    private var performanceChannel: Int? = null
    private var zoneArpeggiatorActive = false
    private val _rangeLearnState = MutableStateFlow(RangeLearnState())
    private val _researchTransferStatus = MutableStateFlow<ResearchTransferStatus>(ResearchTransferStatus.Idle)
    val researchTransferStatus = _researchTransferStatus.asStateFlow()
    private val researchTransfer = ResearchTransferCoordinator { _researchTransferStatus.value = it }
    private val rangeLearner = KeyboardRangeLearner { _rangeLearnState.value = it }
    val sysExVault = SysExCaptureVault(context)
    val arpeggiator = ArpeggiatorEngine { bytes -> midi.send(bytes) }
    val zoneRouter = KeyboardZoneRouter(
        send = { bytes -> midi.send(bytes) },
        sendToArpeggiator = arpeggiator::onMidiMessage,
    )
    val state = midi.state
    internal val rxDiagnostics = midi.rxDiagnostics
    internal fun resetRxDiagnostics() = midi.resetRxDiagnostics()
    private val midiStartupGate = MidiStartupGate(object : MidiStartupGate.Transport {
        override fun connectReceiveOnly() = midi.start(receiveOnly = true)
        override fun disconnect() = midi.stop()
    })
    val midiStartupState = midiStartupGate.state
    val rangeLearnState = _rangeLearnState.asStateFlow()

    init {
        midi.onMessageReceived = { bytes ->
            if (bytes.firstOrNull() == 0xF0.toByte() && bytes.lastOrNull() == 0xF7.toByte()) {
                ResearchTransferReply.inspect(bytes)?.let(researchTransfer::response)
                val midiState = midi.state.value
                sysExVault.capture(
                    bytes = bytes,
                    deviceName = midiState.selectedDevice?.name ?: "Unknown MIDI device",
                    transport = midiState.transport,
                    receivePort = midiState.selectedReceivePort,
                )
            } else if (!rangeLearner.onMidiMessage(bytes)) {
                if (zoneRouter.isRunning()) zoneRouter.onMidiMessage(bytes) else arpeggiator.onMidiMessage(bytes)
            }
        }
    }

    /** Activity foreground alone never opens MIDI devices or prompts for USB access. */
    fun start() = midiStartupGate.onForeground()
    fun requestReceiveOnlyMidi() = midiStartupGate.requestReceiveOnly()
    fun disconnectMidi() = midiStartupGate.disconnect()
    fun stop() {
        stopDemo()
        arpeggiator.clear()
        zoneRouter.stop()
        rangeLearner.cancel()
        sysExVault.stopCapture()
        midiStartupGate.onBackground()
    }
    fun close() {
        midiStartupGate.onBackground()
        midi.close()
        sysExVault.close()
    }
    fun selectDevice(deviceId: Int) = midi.selectDevice(deviceId)
    fun selectReceivePort(portNumber: Int) = midi.selectReceivePort(portNumber)
    fun selectTransmitPort(portNumber: Int) = midi.selectTransmitPort(portNumber)
    fun clearLog() = midi.clearLog()

    /** Debug-only, exact observed User 001 captures. A new dump must verify device acceptance. */
    fun restoreResearchUser001(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            { bytes -> ResearchRestoreGuard.validate(bytes).map { bytes } }, completion)

    fun sendObservedResearchUser0013s(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.OBSERVED_3S_SHA256,
            { bytes -> ResearchRestoreGuard.validateObserved3s(bytes).map { bytes } }, completion)

    fun sendResearchFxProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchFxProbe::generate, completion)

    fun sendResearchKeymapProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchKeymapProbe::generate, completion)

    fun sendResearchAmpProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchAmpProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchFilterProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchFilterProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchAudibleFilterProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchAudibleFilterProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchResonanceProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchResonanceProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchMultiFieldProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchMultiFieldProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchSixFieldProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchSixFieldProbe::generate, completion, requireFreshCapture = true)

    fun sendResearchAudibleBatchProbe(completion: (Result<Unit>) -> Unit) =
        sendResearchUser001(ResearchRestoreGuard.ORIGINAL_SHA256,
            ResearchAudibleBatchProbe::generate, completion, requireFreshCapture = true)

    private fun sendResearchUser001(
        expectedSha256: String,
        prepare: (ByteArray) -> Result<ByteArray>,
        completion: (Result<Unit>) -> Unit,
        requireFreshCapture: Boolean = false,
    ) {
        if (!it.giuseppe.pc1xcontrol.BuildConfig.DEBUG) {
            completion(Result.failure(IllegalStateException("Research transfer is debug-only")))
            return
        }
        if (!sysExVault.state.value.capturing) {
            completion(Result.failure(IllegalStateException("Start SysEx capture before the research transfer")))
            return
        }
        val vaultState = sysExVault.state.value
        val record = if (requireFreshCapture) {
            ResearchFreshCaptureGuard.originalInSession(vaultState, expectedSha256)
        } else {
            vaultState.records.firstOrNull { it.sha256 == expectedSha256 }
        }
        if (record == null) {
            completion(Result.failure(IllegalStateException(if (requireFreshCapture)
                "Capture a fresh original User 001 Program dump in this session first"
            else "Observed User 001 capture is not in the Vault")))
            return
        }
        val verified = runCatching { sysExVault.payload(record) }
            .mapCatching { bytes -> prepare(bytes).getOrThrow() }
        verified.fold({ bytes ->
            val attempt = researchTransfer.begin()
            if (attempt == null) {
                completion(Result.failure(IllegalStateException("Research response still pending")))
                return
            }
            midi.sendResearchSysEx(bytes, { researchTransfer.started(attempt) }) { result ->
                researchTransfer.completed(attempt, result)
                if (result.isSuccess) performanceHandler.postDelayed({ researchTransfer.timeout(attempt) }, 10_000)
                completion(result)
            }
        }, { completion(Result.failure(it)) })
    }

    fun startZones(zones: List<KeyboardZone>): Result<Unit> {
        val arpZones = zones.filter { it.enabled && it.mode == ZoneMode.ARPEGGIATOR }
        if (arpZones.size > 1) return Result.failure(IllegalArgumentException("Only one arpeggiator zone can be active"))
        // Starting zone routing replaces any standalone arpeggiator session.
        arpeggiator.stop()
        zoneArpeggiatorActive = false
        zones.filter { it.enabled && it.mode != ZoneMode.MUTED }.forEach { zone ->
            val result = changeProgram(zone.channel, zone.bankMsb, zone.bankLsb, zone.program)
            if (result.isFailure) return result
        }
        zoneRouter.start(zones)
        arpZones.firstOrNull()?.let { arpZone ->
            arpeggiator.setOutputChannel(arpZone.channel)
            arpeggiator.start()
            zoneArpeggiatorActive = true
        }
        return Result.success(Unit)
    }

    fun stopZones() {
        zoneRouter.stop()
        if (zoneArpeggiatorActive) arpeggiator.stop()
        zoneArpeggiatorActive = false
    }

    fun beginRangeLearn(zoneId: Int) = rangeLearner.begin(zoneId)
    fun cancelRangeLearn() = rangeLearner.cancel()
    fun acknowledgeRangeLearn() {
        if (rangeLearner.state.phase == RangeLearnPhase.COMPLETE) rangeLearner.cancel()
    }

    fun changeProgram(channel: Int, program: Int): Result<Unit> {
        return changeProgram(channel, 0, 0, program)
    }

    /** Selects a PC1X bank (CC0/CC32) before the program number. */
    fun changeProgram(channel: Int, bankMsb: Int, bankLsb: Int, program: Int): Result<Unit> {
        require(channel in 1..16) { "MIDI channel must be 1..16" }
        require(bankMsb in 0..127) { "Bank MSB must be 0..127" }
        require(bankLsb in 0..127) { "Bank LSB must be 0..127" }
        require(program in 0..127) { "MIDI program must be 0..127" }
        val channelIndex = channel - 1
        // The PC1X manual documents the default bank mode as CC0/CC32.
        midi.send(byteArrayOf((0xB0 or channelIndex).toByte(), 0, bankMsb.toByte()),
            DecodedMidiMessage("Control Change", listOf("Channel: $channel", "Controller: 0", "Value: $bankMsb")))
        midi.send(byteArrayOf((0xB0 or channelIndex).toByte(), 32, bankLsb.toByte()),
            DecodedMidiMessage("Control Change", listOf("Channel: $channel", "Controller: 32", "Value: $bankLsb")))
        return midi.send(
            byteArrayOf((0xC0 or channelIndex).toByte(), program.toByte()),
            DecodedMidiMessage("Program Change", listOf("Channel: $channel", "Bank: ${bankMsb * 128 + bankLsb}", "Program: $program")),
        )
    }

    fun setControl(channel: Int, controller: Int, value: Int): Result<Unit> {
        require(channel in 1..16) { "MIDI channel must be 1..16" }
        require(controller in 0..127) { "MIDI controller must be 0..127" }
        require(value in 0..127) { "MIDI control value must be 0..127" }
        return midi.send(
            byteArrayOf((0xB0 or (channel - 1)).toByte(), controller.toByte(), value.toByte()),
            DecodedMidiMessage(
                "Control Change",
                listOf("Channel: $channel", "Controller: $controller", "Value: $value"),
            ),
        )
    }

    fun recallLibraryPreset(channel: Int, preset: LibraryPreset): Result<Unit> {
        val programResult = changeProgram(channel, preset.bankMsb, preset.bankLsb, preset.program)
        if (programResult.isFailure) return programResult
        preset.controls.forEach { control ->
            val result = setControl(channel, control.controller, control.value)
            if (result.isFailure) return result
        }
        return Result.success(Unit)
    }

    /** Plays a short original prog-lead phrase through the Rudess Lead app preset. */
    fun playRudessDemo(channel: Int, preset: LibraryPreset): Result<Unit> {
        stopDemo()
        val recallResult = recallLibraryPreset(channel, preset)
        if (recallResult.isFailure) return recallResult
        performanceChannel = channel

        data class DemoNote(val startMs: Long, val durationMs: Long, val note: Int, val velocity: Int)
        val notes = listOf(
            DemoNote(250, 170, 64, 102), DemoNote(420, 150, 67, 108),
            DemoNote(570, 150, 71, 112), DemoNote(720, 150, 76, 118),
            DemoNote(870, 150, 79, 120), DemoNote(1020, 150, 83, 122),
            DemoNote(1170, 420, 84, 124),
            DemoNote(1660, 130, 83, 112), DemoNote(1790, 130, 81, 108),
            DemoNote(1920, 130, 79, 110), DemoNote(2050, 130, 76, 114),
            DemoNote(2180, 130, 74, 108), DemoNote(2310, 130, 71, 112),
            DemoNote(2440, 260, 72, 118),
            DemoNote(2780, 105, 72, 105), DemoNote(2885, 105, 74, 109),
            DemoNote(2990, 105, 76, 114), DemoNote(3095, 105, 77, 110),
            DemoNote(3200, 105, 79, 118), DemoNote(3305, 105, 81, 116),
            DemoNote(3410, 105, 83, 122), DemoNote(3515, 105, 84, 124),
            DemoNote(3620, 105, 86, 122), DemoNote(3725, 105, 88, 126),
            DemoNote(3830, 520, 91, 127),
            DemoNote(4440, 180, 88, 116), DemoNote(4620, 180, 84, 114),
            DemoNote(4800, 180, 79, 112), DemoNote(4980, 700, 76, 124),
        )
        val status = channel - 1
        notes.forEach { note ->
            schedulePerformance(note.startMs) {
                midi.send(byteArrayOf((0x90 or status).toByte(), note.note.toByte(), note.velocity.toByte()))
            }
            schedulePerformance(note.startMs + note.durationMs) {
                midi.send(byteArrayOf((0x80 or status).toByte(), note.note.toByte(), 0))
            }
        }
        fun bend(atMs: Long, value: Int) {
            schedulePerformance(atMs) {
                midi.send(
                    byteArrayOf(
                        (0xE0 or status).toByte(),
                        (value and 0x7F).toByte(),
                        ((value shr 7) and 0x7F).toByte(),
                    ),
                )
            }
        }
        fun pressure(atMs: Long, value: Int) {
            schedulePerformance(atMs) {
                midi.send(byteArrayOf((0xD0 or status).toByte(), value.toByte()))
            }
        }
        bend(1250, 8192); bend(1370, 9728); bend(1510, 8192)
        bend(3880, 8192); bend(4050, 10624); bend(4300, 8192)
        bend(5200, 8192); bend(5450, 9344); bend(5680, 8192)
        pressure(1280, 20); pressure(1530, 0)
        pressure(3940, 28); pressure(4320, 0)
        pressure(5230, 22); pressure(5700, 0)
        schedulePerformance(5900) { stopDemo() }
        return Result.success(Unit)
    }

    /** Stops a scheduled demo and restores a safe performance state on its MIDI channel. */
    fun stopDemo(): Result<Unit> {
        performanceTasks.forEach(performanceHandler::removeCallbacks)
        performanceTasks.clear()
        val channel = performanceChannel ?: return Result.success(Unit)
        performanceChannel = null
        val status = channel - 1
        midi.send(byteArrayOf((0xD0 or status).toByte(), 0)) // Release channel pressure.
        midi.send(byteArrayOf((0xE0 or status).toByte(), 0, 64)) // Pitch Bend center.
        return setControl(channel, 123, 0) // All Notes Off.
    }

    private fun schedulePerformance(delayMs: Long, action: () -> Unit) {
        val task = Runnable(action)
        performanceTasks += task
        performanceHandler.postDelayed(task, delayMs)
    }

    fun sendRaw(bytes: ByteArray): Result<Unit> = midi.send(bytes)

    // SysEx-specific PC1X commands will be added only after observing/documenting the real protocol.
    fun sendSysEx(bytes: ByteArray): Result<Unit> {
        require(bytes.firstOrNull() == 0xF0.toByte() && bytes.lastOrNull() == 0xF7.toByte()) {
            "SysEx must start with F0 and end with F7"
        }
        return midi.send(bytes)
    }
}
