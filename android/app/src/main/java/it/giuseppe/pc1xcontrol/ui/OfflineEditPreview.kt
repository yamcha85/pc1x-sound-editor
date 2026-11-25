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
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.OfflineEditSession
import it.giuseppe.pc1xcontrol.pc1x.SyntheticFilterPreview

@Composable
internal fun OfflineEditPreview(session: OfflineEditSession) {
    val preview = remember(session) { session.compare() }
    // Derived from the actual validated session; do not hard-code a future draft status.
    val comparisonText = if (preview.differences.isEmpty()) "identical · no changes"
        else "${preview.differences.size} changes"
    val checksumText = if (preview.checksumMatches) "observed checksum matches" else "observed checksum mismatch"
    var syntheticTarget by remember { mutableStateOf(0x00) }
    val syntheticResult = remember(syntheticTarget) {
        val body = ByteArray(1218).apply { this[474] = 0xF4.toByte() }
        SyntheticFilterPreview.inspect(body, SyntheticFilterPreview.Context(
            "1.01", "Synthetic Solar Lead", 0, "SYNTHETIC_UNKNOWN", true
        ), syntheticTarget)
    }
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("OFFLINE EXPERIMENT · PREVIEW ONLY", style = MaterialTheme.typography.titleMedium)
            Text("${preview.program.name ?: "Unnamed"} · ${preview.program.layers.size} layers · ${session.sizeBytes} bytes", style = MaterialTheme.typography.bodyMedium)
            Text("Original / draft: $comparisonText · $checksumText", style = MaterialTheme.typography.bodyMedium)
            Text("Editing and device transfer are unavailable. Mappings are not yet verified for general PC1X Programs.", style = MaterialTheme.typography.bodySmall)
            Text("FILTER COARSE · SYNTHETIC EXAMPLE", style = MaterialTheme.typography.titleSmall)
            Text("Candidate body offset 474 · raw %02X → %02X".format(syntheticResult.before, syntheticResult.proposed))
            Text("PC2 hypothesis: signed semitone relative to C4. PC1X units, range and algorithm remain unverified.", style = MaterialTheme.typography.bodySmall)
            Row {
                TextButton(onClick = { syntheticTarget = 0xF4 }) { Text("F4") }
                TextButton(onClick = { syntheticTarget = 0x00 }) { Text("00") }
            }
            Row {
                TextButton(onClick = {}, enabled = false) { Text("UNDO") }
                TextButton(onClick = {}, enabled = false) { Text("RESET") }
            }
        }
    }
}
