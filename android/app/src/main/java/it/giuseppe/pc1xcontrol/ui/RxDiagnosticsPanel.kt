package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticView
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticsCounter

/** Observes only; reset clears local counters and does not touch transport. */
@Composable
internal fun RxDiagnosticsPanel(view: RxDiagnosticView, counts: RxDiagnosticsCounter.Counts, onReset: () -> Unit) {
    val phase = when (view.phase) {
        RxDiagnosticView.Phase.OFFLINE -> "Offline · no receive session authorized"
        RxDiagnosticView.Phase.PERMISSION -> "Waiting for Android USB permission"
        RxDiagnosticView.Phase.CONNECTING -> "Connecting receive-only session"
        RxDiagnosticView.Phase.CONNECTED -> "Receive port ready"
        RxDiagnosticView.Phase.DISCONNECTED -> "Disconnected · no receive port"
        RxDiagnosticView.Phase.DENIED -> "Permission denied"
        RxDiagnosticView.Phase.ERROR -> "Receive session error"
    }
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("RECEIVE-ONLY SESSION DIAGNOSTICS", style = MaterialTheme.typography.titleMedium)
            Text(phase, style = MaterialTheme.typography.bodyLarge)
            Text("Device: ${view.device ?: "—"} · Transport: ${view.transport ?: "—"} · RX port: ${view.port?.toString() ?: "—"}")
            Text("Complete messages since reset (maximum 1,000,000 per count): ${counts.total}")
            Text("Notes ${counts.notes} · Controls ${counts.controls} · SysEx ${counts.sysex} · Other ${counts.other}")
            TextButton(onClick = onReset) { Text("RESET DIAGNOSTICS") }
            Text("Observation only; no messages sent by this panel. Detection does not establish PC1X compatibility.", style = MaterialTheme.typography.bodySmall)
        }
    }
}
