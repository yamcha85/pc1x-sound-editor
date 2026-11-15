package it.giuseppe.pc1xcontrol.midi

import it.giuseppe.pc1xcontrol.model.ConnectionStatus
import it.giuseppe.pc1xcontrol.model.MidiUiState
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate

/** Pure projection: observes existing state, does not access any transport. */
internal data class RxDiagnosticView(val phase: Phase, val device: String?, val transport: String?, val port: Int?) {
    enum class Phase { OFFLINE, PERMISSION, CONNECTING, CONNECTED, DISCONNECTED, DENIED, ERROR }
    companion object {
        fun from(gate: MidiStartupGate.State, midi: MidiUiState): RxDiagnosticView {
            val error = gate.error ?: if (gate.receiveOnlyRequested) midi.error else null
            val phase = when {
                error != null && error.contains("denied", ignoreCase = true) -> Phase.DENIED
                error != null -> Phase.ERROR
                !gate.foreground || !gate.receiveOnlyRequested -> Phase.OFFLINE
                midi.permissionPending -> Phase.PERMISSION
                midi.status == ConnectionStatus.ERROR -> Phase.ERROR
                midi.status == ConnectionStatus.CONNECTED && midi.receiveReady -> Phase.CONNECTED
                midi.status == ConnectionStatus.OPENING || midi.status == ConnectionStatus.CONNECTED -> Phase.CONNECTING
                else -> Phase.DISCONNECTED
            }
            val live = phase in setOf(Phase.PERMISSION, Phase.CONNECTING, Phase.CONNECTED, Phase.DISCONNECTED, Phase.ERROR, Phase.DENIED) && gate.receiveOnlyRequested
            val name = if (live) midi.selectedDevice?.name?.filterNot(Char::isISOControl)?.take(80) else null
            return RxDiagnosticView(phase, name, if (live && midi.selectedDevice != null) midi.transport else null,
                if (live && midi.selectedDevice != null) midi.selectedReceivePort else null)
        }
    }
}
