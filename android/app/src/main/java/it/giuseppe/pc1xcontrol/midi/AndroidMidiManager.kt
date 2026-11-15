package it.giuseppe.pc1xcontrol.midi

import android.content.Context
import android.hardware.usb.UsbDevice
import android.media.midi.MidiDevice
import android.media.midi.MidiDeviceInfo
import android.media.midi.MidiDeviceStatus
import android.media.midi.MidiInputPort
import android.media.midi.MidiManager
import android.media.midi.MidiOutputPort
import android.media.midi.MidiReceiver
import android.os.Handler
import android.os.HandlerThread
import android.os.Looper
import android.util.Log
import it.giuseppe.pc1xcontrol.model.ConnectionStatus
import it.giuseppe.pc1xcontrol.model.MidiDeviceSummary
import it.giuseppe.pc1xcontrol.model.MidiLogEntry
import it.giuseppe.pc1xcontrol.model.MidiPort
import it.giuseppe.pc1xcontrol.model.MidiUiState
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import java.io.IOException
import java.util.concurrent.atomic.AtomicLong

class AndroidMidiManager(private val context: Context) : AutoCloseable {
    /** Optional consumer for higher-level features such as the app arpeggiator. */
    var onMessageReceived: ((ByteArray) -> Unit)? = null
    private val midiManager = context.getSystemService(MidiManager::class.java)
    private val mainHandler = Handler(Looper.getMainLooper())
    private val midiThread = HandlerThread("PC1X-MIDI-I/O").apply { start() }
    private val midiHandler = Handler(midiThread.looper)
    private val receiveThread = HandlerThread("PC1X-MIDI-RX-OPEN").apply { start() }
    private val receiveHandler = Handler(receiveThread.looper)
    private val _state = MutableStateFlow(MidiUiState())
    val state: StateFlow<MidiUiState> = _state.asStateFlow()

    @Volatile private var started = false
    // Default and current UI permission: receive only; no transmit port opened.
    @Volatile private var receiveOnly = true
    private val openGeneration = AtomicLong()
    @Volatile private var midiDevice: MidiDevice? = null
    @Volatile private var receivePort: MidiOutputPort? = null
    @Volatile private var transmitPort: MidiInputPort? = null
    @Volatile private var directUsb: DirectUsbMidi? = null
    private val logIds = AtomicLong()

    private val rxCounter = RxDiagnosticsCounter()
    internal val rxDiagnostics = rxCounter.state
    internal fun resetRxDiagnostics() = rxCounter.reset()
    private var processingGeneration = -1L
    private val streamParser = MidiStreamParser(onMessage = { bytes -> recordReceivedMessage(bytes, processingGeneration) })
    private fun acceptReceived(data: ByteArray, offset: Int, count: Int, generation: Long) {
        synchronized(streamParser) {
            if (!started || generation != openGeneration.get()) return
            processingGeneration = generation
            streamParser.accept(data, offset, count)
        }
    }
    private fun receiverFor(generation: Long) = object : MidiReceiver() {
        override fun onSend(data: ByteArray, offset: Int, count: Int, timestamp: Long) {
            acceptReceived(data, offset, count, generation)
        }
    }

    private val deviceCallback = object : MidiManager.DeviceCallback() {
        override fun onDeviceAdded(device: MidiDeviceInfo) = refreshDevices(preferredDeviceId = device.id)

        override fun onDeviceRemoved(device: MidiDeviceInfo) {
            if (_state.value.selectedDeviceId == device.id) {
                closeConnectionAsync()
                streamParser.reset()
            }
            refreshDevices()
        }

        override fun onDeviceStatusChanged(status: MidiDeviceStatus) {
            refreshDevices()
        }
    }

    /** Never called during Activity startup; only after explicit opt-in. */
    fun start(receiveOnly: Boolean = true) {
        if (started) return
        this.receiveOnly = receiveOnly
        started = true
        try {
            midiManager.registerDeviceCallback(deviceCallback, mainHandler)
            refreshDevices()
        } catch (error: RuntimeException) {
            started = false
            runCatching { midiManager.unregisterDeviceCallback(deviceCallback) }
            closeConnectionAsync()
            throw error
        }
    }

    fun stop() {
        if (!started) return
        started = false
        midiManager.unregisterDeviceCallback(deviceCallback)
        closeConnectionAsync()
        _state.value = _state.value.copy(status = ConnectionStatus.NO_DEVICE)
    }

    fun selectDevice(deviceId: Int) {
        if (_state.value.selectedDeviceId == deviceId) return
        val device = _state.value.devices.firstOrNull { it.id == deviceId } ?: return
        _state.value = _state.value.copy(
            selectedDeviceId = deviceId,
            selectedReceivePort = device.receivePorts.firstOrNull()?.number,
            selectedTransmitPort = device.transmitPorts.firstOrNull()?.number,
            error = null,
        )
        scheduleOpenSelectedDevice()
    }

    fun selectReceivePort(portNumber: Int) {
        if (!started || _state.value.selectedReceivePort == portNumber) return
        _state.value = _state.value.copy(selectedReceivePort = portNumber, error = null)
        if (directUsb != null) return
        val device = midiDevice ?: return
        val generation = openGeneration.get()
        receiveHandler.post {
            receivePort?.closeQuietly()
            receivePort = null
            openReceivePort(device, portNumber, generation)
        }
    }

    fun selectTransmitPort(portNumber: Int) {
        if (!started || _state.value.selectedTransmitPort == portNumber) return
        _state.value = _state.value.copy(selectedTransmitPort = portNumber, error = null)
        if (directUsb != null || receiveOnly) return
        val device = midiDevice ?: return
        val generation = openGeneration.get()
        midiHandler.post {
            transmitPort?.closeQuietly()
            transmitPort = null
            openTransmitPort(device, portNumber, generation)
        }
    }

    fun send(bytes: ByteArray, description: DecodedMidiMessage? = null): Result<Unit> {
        if (receiveOnly || !_state.value.transmitReady) return Result.failure(
            IllegalStateException("No MIDI transmit port is open"),
        )
        val message = bytes.copyOf()
        midiHandler.post {
            runCatching {
                val direct = directUsb
                if (direct != null) {
                    direct.send(message, _state.value.selectedTransmitPort ?: 0)
                } else {
                    val port = transmitPort ?: error("MIDI transmit port was disconnected")
                    port.send(message, 0, message.size)
                }
                val decoded = description ?: MidiMessageDecoder.decode(message)
                recordLog(MidiLogEntry.Direction.TX, message, decoded)
                Log.i(TAG, "TX RAW: ${message.toHexString()}")
                Log.i(TAG, "TX: ${decoded.toLogString()}")
            }.onFailure { error ->
                val shouldReconnect = _state.value.transmitReady
                reportError("MIDI send failed", error)
                _state.value = _state.value.copy(transmitReady = false)
                if (shouldReconnect && started) {
                    mainHandler.post {
                        if (started) scheduleOpenSelectedDevice()
                    }
                }
            }
        }
        return Result.success(Unit)
    }

    /** One laboratory transfer. Completion means Android's send returned, not device acceptance. */
    fun sendResearchSysEx(bytes: ByteArray, onStarted: () -> Unit, completion: (Result<Unit>) -> Unit) {
        val snapshot = _state.value
        val deviceId = snapshot.selectedDeviceId
        val generation = openGeneration.get()
        if (receiveOnly || !snapshot.transmitReady || !snapshot.receiveReady || snapshot.transport != "Android MIDI" ||
            snapshot.selectedDevice?.name != "CME Pro C2MIDI Pro" || snapshot.selectedReceivePort != 0 ||
            snapshot.selectedTransmitPort != 0 || deviceId == null) {
            completion(Result.failure(IllegalStateException("CME MIDI IN and OUT on port 0 required")))
            return
        }
        val message = bytes.copyOf()
        val queued = midiHandler.post {
            val result = runCatching {
                val current = _state.value
                check(started && generation == openGeneration.get() && current.selectedDeviceId == deviceId &&
                    current.selectedReceivePort == 0 && current.selectedTransmitPort == 0 &&
                    current.receiveReady && current.transmitReady && directUsb == null) {
                    "MIDI connection changed before transfer"
                }
                val port = transmitPort ?: error("MIDI output disconnected")
                onStarted()
                port.send(message, 0, message.size)
                Log.i(TAG, "RESEARCH TX: hash-locked User 001 SysEx handed to Android (${message.size} bytes); readback required")
                Unit
            }
            result.exceptionOrNull()?.let { Log.e(TAG, "RESEARCH TX failed; transfer may be partial", it) }
            mainHandler.post { completion(result) }
        }
        if (!queued) completion(Result.failure(IllegalStateException("MIDI worker unavailable")))
    }

    fun clearLog() {
        _state.value = _state.value.copy(log = emptyList())
    }

    override fun close() {
        stop()
        midiThread.quitSafely()
        receiveThread.quitSafely()
    }

    private fun refreshDevices(preferredDeviceId: Int? = null) {
        if (!started) return
        val infos = midiManager.devices.toList()
        val summaries = infos.map(::summarize).sortedBy { it.name.lowercase() }
        val currentId = _state.value.selectedDeviceId
        val selectedId = when {
            currentId != null && summaries.any { it.id == currentId } -> currentId
            preferredDeviceId != null && summaries.any { it.id == preferredDeviceId } -> preferredDeviceId
            else -> summaries.firstOrNull()?.id
        }

        val selected = summaries.firstOrNull { it.id == selectedId }
        val deviceChanged = currentId != selectedId
        _state.value = _state.value.copy(
            devices = summaries,
            selectedDeviceId = selectedId,
            selectedReceivePort = if (deviceChanged) selected?.receivePorts?.firstOrNull()?.number
                else validPort(_state.value.selectedReceivePort, selected?.receivePorts.orEmpty()),
            selectedTransmitPort = if (deviceChanged) selected?.transmitPorts?.firstOrNull()?.number
                else validPort(_state.value.selectedTransmitPort, selected?.transmitPorts.orEmpty()),
            status = if (selected == null) ConnectionStatus.NO_DEVICE else _state.value.status,
            error = if (selected == null) null else _state.value.error,
        )

        if (selected == null) {
            closeConnectionAsync()
        } else if (deviceChanged || _state.value.status !in setOf(ConnectionStatus.OPENING, ConnectionStatus.CONNECTED)) {
            scheduleOpenSelectedDevice()
        }
    }

    private fun scheduleOpenSelectedDevice() {
        if (!started) return // Cannot schedule an open before explicit opt-in.
        val selectedId = _state.value.selectedDeviceId ?: return
        val generation = openGeneration.incrementAndGet()
        rxCounter.begin(generation)
        _state.value = _state.value.copy(status = ConnectionStatus.OPENING, error = null,
            receiveReady = false, transmitReady = false, permissionPending = false)
        midiHandler.post { openSelectedDevice(selectedId, generation) }
    }

    private fun openSelectedDevice(selectedId: Int, generation: Long) {
        closeConnection()
        if (generation != openGeneration.get() || !started) return
        val info = midiManager.devices.firstOrNull { it.id == selectedId } ?: run {
            mainHandler.post(::refreshDevices)
            return
        }
        Log.i(TAG, "Opening MIDI device: ${deviceName(info)}")
        val usb = info.properties.getParcelable<UsbDevice>(MidiDeviceInfo.PROPERTY_USB_DEVICE)
        if (usb != null && usb.vendorId == 0x1A86 && usb.productId == 0x752D) {
            Log.i(TAG, "CH345 compatibility: using direct USB transport to bypass blocked ALSA open")
            _state.value = _state.value.copy(transport = "Direct USB (CH345)")
            val direct = DirectUsbMidi(context,
                onBytes = { bytes -> acceptReceived(bytes, 0, bytes.size, generation) },
                onReady = {
                    if (generation == openGeneration.get() && started) {
                        _state.value = _state.value.copy(status = ConnectionStatus.CONNECTED,
                            receiveReady = true, transmitReady = !receiveOnly, error = null, permissionPending = false)
                    }
                },
                onError = { message ->
                    if (generation == openGeneration.get() && started) reportError(message, null)
                },
                onDetached = {
                    if (generation == openGeneration.get() && started) {
                        rxCounter.end(generation)
                        _state.value = _state.value.copy(status = ConnectionStatus.NO_DEVICE,
                            receiveReady = false, transmitReady = false, error = null, permissionPending = false)
                    }
                },
                onPermissionRequested = {
                    if (generation == openGeneration.get() && started) _state.update { it.copy(permissionPending = true) }
                },
                onPermissionResolved = {
                    if (generation == openGeneration.get() && started) _state.update { it.copy(permissionPending = false) }
                }, receiveOnly = receiveOnly)
            directUsb = direct
            direct.open(usb)
            return
        }
        _state.value = _state.value.copy(transport = "Android MIDI")
        midiManager.openDevice(info, { openedDevice ->
            Log.i(TAG, "MIDI device open callback received: ${openedDevice != null}")
            if (generation != openGeneration.get() || !started) {
                openedDevice?.closeQuietly()
                return@openDevice
            }
            if (openedDevice == null) {
                reportError("Unable to open MIDI device", null)
                return@openDevice
            }
            midiDevice = openedDevice
            _state.value = _state.value.copy(status = ConnectionStatus.OPENING, error = null)
            Log.i(TAG, "MIDI device connected; opening selected ports independently")
            mainHandler.postDelayed({
                if (generation == openGeneration.get() && _state.value.status == ConnectionStatus.OPENING) {
                    val message = "MIDI device detected, but its driver did not open any port"
                    Log.e(TAG, message)
                    _state.value = _state.value.copy(status = ConnectionStatus.ERROR, error = message)
                }
            }, PORT_OPEN_TIMEOUT_MS)
            val transmitNumber = _state.value.selectedTransmitPort
            if (!receiveOnly && transmitNumber != null) {
                // Never open a port inline from OnDeviceOpenedListener. Some Android USB-MIDI
                // services wait for this callback to return before servicing port-open requests.
                midiHandler.post { openTransmitPort(openedDevice, transmitNumber, generation) }
            }
            val receiveNumber = _state.value.selectedReceivePort
            if (receiveNumber != null) {
                receiveHandler.post { openReceivePort(openedDevice, receiveNumber, generation) }
            }
        }, midiHandler)
    }

    private fun openReceivePort(device: MidiDevice, receiveNumber: Int, generation: Long) {
        // A queued callback from an older session must not open a port after stop/restart.
        if (!started || generation != openGeneration.get()) return
        try {
            Log.i(TAG, "Opening receive port $receiveNumber")
            val openedReceivePort = device.openOutputPort(receiveNumber)
                ?: throw IOException("Cannot open receive port $receiveNumber")
            if (generation != openGeneration.get() || !started) {
                openedReceivePort.closeQuietly()
                return
            }
            Log.i(TAG, "Receive port $receiveNumber object open; connecting receiver")
            openedReceivePort.connect(receiverFor(generation))
            receivePort = openedReceivePort
            _state.value = _state.value.copy(status = ConnectionStatus.CONNECTED, error = null, receiveReady = true)
            Log.i(TAG, "Receive port $receiveNumber receiver connected")
        } catch (error: Exception) {
            Log.e(TAG, "Unable to open MIDI receive port $receiveNumber", error)
        }
    }

    private fun openTransmitPort(device: MidiDevice, transmitNumber: Int, generation: Long) {
        if (receiveOnly) return // Also protects previously queued asynchronous open tasks.
        try {
            Log.i(TAG, "Opening transmit port $transmitNumber")
            val openedTransmitPort = device.openInputPort(transmitNumber)
                ?: throw IOException("Cannot open transmit port $transmitNumber")
            if (generation != openGeneration.get() || !started) {
                openedTransmitPort.closeQuietly()
                return
            }
            transmitPort = openedTransmitPort
            _state.value = _state.value.copy(status = ConnectionStatus.CONNECTED, error = null, transmitReady = true)
            Log.i(TAG, "Transmit port $transmitNumber open")
        } catch (error: Exception) {
            Log.e(TAG, "Unable to open MIDI transmit port $transmitNumber", error)
        }
    }

    private fun closeConnection() {
        directUsb?.close()
        directUsb = null
        receivePort?.closeQuietly()
        transmitPort?.closeQuietly()
        midiDevice?.closeQuietly()
        receivePort = null
        transmitPort = null
        midiDevice = null
        synchronized(streamParser) { streamParser.reset() }
    }

    private fun closeConnectionAsync() {
        val closedGeneration = openGeneration.getAndIncrement()
        rxCounter.end(closedGeneration)
        _state.value = _state.value.copy(receiveReady = false, transmitReady = false, permissionPending = false)
        midiHandler.post(::closeConnection)
    }

    private fun recordReceivedMessage(bytes: ByteArray, generation: Long) {
        rxCounter.accept(generation, bytes.firstOrNull()?.toInt() ?: return)
        val decoded = MidiMessageDecoder.decode(bytes)
        recordLog(MidiLogEntry.Direction.RX, bytes, decoded)
        onMessageReceived?.invoke(bytes.copyOf())
    }

    private fun recordLog(
        direction: MidiLogEntry.Direction,
        bytes: ByteArray,
        decoded: DecodedMidiMessage,
    ) {
        val entry = MidiLogEntry(
            id = logIds.incrementAndGet(),
            timestampMillis = System.currentTimeMillis(),
            direction = direction,
            rawHex = bytes.toHexString(),
            title = decoded.title,
            details = decoded.details,
        )
        _state.update { current -> current.copy(log = (listOf(entry) + current.log).take(MAX_LOG_ENTRIES)) }
    }

    private fun reportError(message: String, error: Throwable?) {
        val detail = error?.message?.let { "$message: $it" } ?: message
        Log.e(TAG, detail, error)
        _state.value = _state.value.copy(status = ConnectionStatus.ERROR, error = detail, permissionPending = false)
    }

    private fun summarize(info: MidiDeviceInfo): MidiDeviceSummary {
        val receive = mutableListOf<MidiPort>()
        val transmit = mutableListOf<MidiPort>()
        info.ports.forEach { port ->
            val summary = MidiPort(port.portNumber, port.name.orEmpty().ifBlank { "Port ${port.portNumber}" })
            // Android names ports from the peripheral's perspective: its OUTPUT is our receive port.
            if (port.type == MidiDeviceInfo.PortInfo.TYPE_OUTPUT) receive += summary else transmit += summary
        }
        return MidiDeviceSummary(info.id, deviceName(info), receive, transmit)
    }

    private fun deviceName(info: MidiDeviceInfo): String {
        val properties = info.properties
        return properties.getString(MidiDeviceInfo.PROPERTY_NAME)
            ?: properties.getString(MidiDeviceInfo.PROPERTY_PRODUCT)
            ?: properties.getString(MidiDeviceInfo.PROPERTY_MANUFACTURER)
            ?: "MIDI device ${info.id}"
    }

    private fun validPort(selected: Int?, ports: List<MidiPort>): Int? =
        selected?.takeIf { number -> ports.any { it.number == number } } ?: ports.firstOrNull()?.number

    private fun DecodedMidiMessage.toLogString(): String =
        (listOf(title.replace(" ", "")) + details.map { it.replace(": ", "=").replace(" ", "") })
            .joinToString(" ")

    private fun AutoCloseable.closeQuietly() {
        try {
            close()
        } catch (error: Exception) {
            Log.w(TAG, "Error while closing MIDI resource", error)
        }
    }

    companion object {
        const val TAG = "PC1X-MIDI"
        private const val MAX_LOG_ENTRIES = 300
        private const val PORT_OPEN_TIMEOUT_MS = 5_000L
    }
}
