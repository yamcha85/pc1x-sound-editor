package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.OfflineEditSession

@Composable
internal fun OfflineEditPreview(session: OfflineEditSession) {
    val preview = remember(session) { session.compare() }
    // Derived from the actual validated session; do not hard-code a future draft status.
    val comparisonText = if (preview.differences.isEmpty()) "identical · no changes"
        else "${preview.differences.size} changes"
    val checksumText = if (preview.checksumMatches) "observed checksum matches" else "observed checksum mismatch"
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("OFFLINE EXPERIMENT · PREVIEW ONLY", style = MaterialTheme.typography.titleMedium)
            Text("${preview.program.name ?: "Unnamed"} · ${preview.program.layers.size} layers · ${session.sizeBytes} bytes", style = MaterialTheme.typography.bodyMedium)
            Text("Original / draft: $comparisonText · $checksumText", style = MaterialTheme.typography.bodyMedium)
            Text("Editing and device transfer are unavailable. Mappings are not yet verified for general PC1X Programs.", style = MaterialTheme.typography.bodySmall)
            Row {
                TextButton(onClick = {}, enabled = false) { Text("UNDO") }
                TextButton(onClick = {}, enabled = false) { Text("RESET") }
            }
        }
    }
}
