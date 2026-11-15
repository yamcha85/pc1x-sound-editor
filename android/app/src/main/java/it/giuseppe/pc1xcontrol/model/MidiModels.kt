package it.giuseppe.pc1xcontrol.model

data class MidiPort(
    val number: Int,
    val name: String,
)

data class MidiDeviceSummary(
    val id: Int,
    val name: String,
    val receivePorts: List<MidiPort>,
    val transmitPorts: List<MidiPort>,
)

enum class ConnectionStatus {
    NO_DEVICE,
    OPENING,
    CONNECTED,
    ERROR,
}

data class MidiLogEntry(
    val id: Long,
    val timestampMillis: Long,
    val direction: Direction,
    val rawHex: String,
    val title: String,
    val details: List<String>,
) {
    enum class Direction { RX, TX }
}

data class MidiUiState(
    val status: ConnectionStatus = ConnectionStatus.NO_DEVICE,
    val devices: List<MidiDeviceSummary> = emptyList(),
    val selectedDeviceId: Int? = null,
    val selectedReceivePort: Int? = null,
    val selectedTransmitPort: Int? = null,
    val error: String? = null,
    val receiveReady: Boolean = false,
    val permissionPending: Boolean = false,
    val transmitReady: Boolean = false,
    val transport: String = "Android MIDI",
    val log: List<MidiLogEntry> = emptyList(),
) {
    val selectedDevice: MidiDeviceSummary?
        get() = devices.firstOrNull { it.id == selectedDeviceId }
}
