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
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate

/**
 * Explicit foreground opt-in. This control never sends any MIDI message,
 * opens only reception and never grants an outbound transmission channel.
 */
@Composable
internal fun MidiReceiveOnlyOptInPanel(
    state: MidiStartupGate.State,
    receiveReady: Boolean,
    onConnect: () -> Unit,
    onDisconnect: () -> Unit,
) {
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("MIDI CONNECTION · OFFLINE BY DEFAULT", style = MaterialTheme.typography.titleMedium)
            Text("Opening the app and refreshing the inventory never opens MIDI ports.",
                style = MaterialTheme.typography.bodyMedium)
            Text("Receive-only is explicit. No MIDI messages, Program changes or SysEx are sent by enabling it.",
                style = MaterialTheme.typography.bodySmall)
            if (state.receiveOnlyRequested) {
                Text(if (receiveReady) "MIDI reception ready; TRANSMISSION DISABLED."
                     else "Receive-only connection requested; waiting for an input signal/port.")
                TextButton(onClick = onDisconnect) { Text("DISCONNECT MIDI") }
            } else {
                Text("No MIDI connection authorized in this foreground session.")
                TextButton(onClick = onConnect, enabled = state.foreground) {
                    Text("ENABLE MIDI RECEIVE ONLY")
                }
            }
            state.error?.let { Text(it, color = Color(0xFFFFC4B8)) }
            Text("PC1X compatibility, audio and OS remain unverified; MIDI transmission requires separate future authorization.",
                style = MaterialTheme.typography.bodySmall)
        }
    }
}
