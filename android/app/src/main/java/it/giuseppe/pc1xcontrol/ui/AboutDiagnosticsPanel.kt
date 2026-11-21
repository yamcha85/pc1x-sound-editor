package it.giuseppe.pc1xcontrol.ui

import android.os.Build
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.BuildConfig

/** Local diagnostics only; it does not enumerate devices or open MIDI ports. */
@Composable
internal fun AboutDiagnosticsPanel(midiPhase: String) {
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("APP & DEVICE", style = MaterialTheme.typography.titleLarge, color = MaterialTheme.colorScheme.primary)
            Text("PC1X Next · ${BuildConfig.VERSION_NAME}", style = MaterialTheme.typography.titleMedium)
            Text("Source commit: ${BuildConfig.SOURCE_COMMIT}")
            Text("Android API: ${Build.VERSION.SDK_INT}")
            Text("MIDI session: $midiPhase")
            Text("Startup mode: OFFLINE. This page does not request permission, scan USB devices, or send MIDI.")
            Text("Program parameter candidates remain read-only unless an exact field and context have been verified.", style = MaterialTheme.typography.bodySmall)
        }
    }
}
