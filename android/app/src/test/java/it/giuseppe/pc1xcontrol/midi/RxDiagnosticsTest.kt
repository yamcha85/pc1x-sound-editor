package it.giuseppe.pc1xcontrol.midi

import it.giuseppe.pc1xcontrol.model.ConnectionStatus
import it.giuseppe.pc1xcontrol.model.MidiDeviceSummary
import it.giuseppe.pc1xcontrol.model.MidiUiState
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate
import org.junit.Assert.*
import org.junit.Test

class RxDiagnosticsTest {
    @Test fun countersAreBoundedResettableAndIgnoreStaleEvents() {
        val counter = RxDiagnosticsCounter(2)
        counter.begin(4); counter.accept(4, 0x90); counter.accept(4, 0xb0); counter.accept(4, 0xf0)
        assertEquals(2, counter.state.value.total); assertEquals(1, counter.state.value.sysex)
        counter.begin(5); counter.accept(4, 0x90); assertEquals(1, counter.state.value.notes)
        counter.end(4); counter.accept(5, 0x90); assertEquals(2, counter.state.value.notes)
        counter.end(5); counter.accept(5, 0x90); assertEquals(2, counter.state.value.notes)
        counter.reset(); assertEquals(RxDiagnosticsCounter.Counts(), counter.state.value)
    }
    @Test fun concurrentMessagesAreCountedAndOldSessionsIgnored() {
        val counter = RxDiagnosticsCounter(); counter.begin(7)
        val threads = (1..8).map { Thread { repeat(500) { counter.accept(7, 0x90) } }.apply { start() } }
        threads.forEach { it.join() }; assertEquals(4000, counter.state.value.total)
        counter.end(7); counter.begin(8)
        counter.begin(7); counter.end(7)
        counter.accept(7, 0x90); counter.accept(8, 0x80)
        assertEquals(4001, counter.state.value.notes)
    }
    @Test fun delayedBeginAfterCloseCannotReactivateOldSession() {
        val counter = RxDiagnosticsCounter()
        counter.end(11); counter.begin(11); counter.accept(11, 0x90)
        assertEquals(0, counter.state.value.total)
        counter.begin(12); counter.end(11); counter.accept(12, 0x90)
        assertEquals(1, counter.state.value.total)
    }
    @Test fun projectionHandlesPermissionDenialDisconnectAndLifecycle() {
        val gate = MidiStartupGate.State(foreground = true, receiveOnlyRequested = true)
        val device = MidiDeviceSummary(12, "MIDI test", emptyList(), emptyList())
        val base = MidiUiState(devices = listOf(device), selectedDeviceId = 12, selectedReceivePort = 2)
        fun phase(g: MidiStartupGate.State, s: MidiUiState) = RxDiagnosticView.from(g, s).phase
        assertEquals(RxDiagnosticView.Phase.OFFLINE, phase(MidiStartupGate.State(), base))
        assertEquals(RxDiagnosticView.Phase.DISCONNECTED, phase(gate, base))
        assertEquals(RxDiagnosticView.Phase.PERMISSION, phase(gate, base.copy(permissionPending = true)))
        assertEquals(RxDiagnosticView.Phase.CONNECTING, phase(gate, base.copy(status = ConnectionStatus.OPENING)))
        val connected = base.copy(status = ConnectionStatus.CONNECTED, receiveReady = true)
        assertEquals(RxDiagnosticView.Phase.CONNECTED, phase(gate, connected))
        assertEquals(2, RxDiagnosticView.from(gate, connected).port)
        assertEquals(RxDiagnosticView.Phase.DENIED, phase(gate, base.copy(error = "USB access denied")))
        assertEquals(RxDiagnosticView.Phase.ERROR, phase(gate, base.copy(status = ConnectionStatus.ERROR)))
        assertEquals(RxDiagnosticView.Phase.OFFLINE, phase(gate.copy(foreground = false, receiveOnlyRequested = false), connected))
        assertNull(RxDiagnosticView.from(MidiStartupGate.State(), connected).device)
    }
}
