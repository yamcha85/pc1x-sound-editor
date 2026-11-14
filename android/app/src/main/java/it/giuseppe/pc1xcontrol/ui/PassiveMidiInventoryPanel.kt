package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.midi.AndroidPassiveMidiInventory
import it.giuseppe.pc1xcontrol.midi.PassiveMidiInventory

@Composable
internal fun PassiveMidiInventoryPanel() {
    val context = LocalContext.current
    val provider = remember(context) { AndroidPassiveMidiInventory(context.applicationContext) }
    val inventory = remember(provider) { PassiveMidiInventory(provider) }
    var state by remember(inventory) { mutableStateOf(PassiveMidiInventory.State()) }
    DisposableEffect(provider) {
        try { provider.start { state = inventory.refresh() }; state = inventory.refresh() }
        catch (_: SecurityException) { state = PassiveMidiInventory.State(error = "MIDI inventory unavailable: Android denied access.") }
        catch (_: RuntimeException) { state = PassiveMidiInventory.State(error = "MIDI inventory unavailable on this device.") }
        onDispose { provider.close() }
    }
    PassiveMidiInventoryContent(state) { state = inventory.refresh() }
}

@Composable
internal fun PassiveMidiInventoryContent(state: PassiveMidiInventory.State, onRefresh: () -> Unit) {
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("PASSIVE MIDI INVENTORY", style = MaterialTheme.typography.titleMedium)
            Text("Passive diagnostics: no MIDI data sent by this panel. A separate opt-in is required for receive-only connection; MIDI outbound is disabled by default.", style = MaterialTheme.typography.bodyMedium)
            Text("Visible in Android does not establish a PC1X connection. Device input/output directions are relative to the device.", style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = onRefresh, colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) { Text("REFRESH") }
            if (state.error != null) Text(state.error, color = Color(0xFFFFC4B8))
            else if (state.devices.isEmpty()) Text("No Android MIDI devices visible. Check the USB interface and Android availability.")
            else state.devices.forEach { device ->
                Text("${device.name} · ${device.type} · visible", style = MaterialTheme.typography.titleSmall)
                Text("${device.inputs} input / ${device.outputs} output · PC1X connection unverified")
                device.ports.forEach { port -> Text("${port.direction} ${port.number}: ${port.name} · ${port.status}", style = MaterialTheme.typography.bodySmall) }
            }
        }
    }
}
