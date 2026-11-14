package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.ResearchDiffModel

@Composable
internal fun ResearchDiffPanel(state: ResearchDiffModel.State, loading: Boolean, onSelect: (ResearchDiffModel.Side) -> Unit, onCompare: () -> Unit, onClear: () -> Unit) {
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("COMPARE LOCAL PROGRAMS · READ ONLY", style = MaterialTheme.typography.titleMedium)
            Text("RAW differences · structural hypothesis, not verified PC1X sound parameters.", style = MaterialTheme.typography.bodySmall)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                TextButton(onClick = { onSelect(ResearchDiffModel.Side.A) }, modifier = Modifier.weight(1f), enabled = !loading, colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) { Text("CHOOSE A") }
                TextButton(onClick = { onSelect(ResearchDiffModel.Side.B) }, modifier = Modifier.weight(1f), enabled = !loading, colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) { Text("CHOOSE B") }
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                TextButton(onClick = onCompare, modifier = Modifier.weight(1f), enabled = !loading && state.a != null && state.b != null, colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) { Text("COMPARE") }
                TextButton(onClick = onClear, modifier = Modifier.weight(1f), colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) { Text("CLEAR") }
            }
            if (loading) Text("Reading…", style = MaterialTheme.typography.bodySmall)
            listOf("A" to state.a, "B" to state.b).forEach { (label, item) ->
                Text(if (item == null) "$label: not selected" else "$label: ${item.name} · ${item.layers} layer(s) · SHA-256 ${item.hash}…", style = MaterialTheme.typography.bodyMedium)
            }
            state.error?.let { Text(it, color = Color(0xFFFFC4B8), style = MaterialTheme.typography.bodyMedium) }
            state.report?.let { report ->
                Text("${report.programName} · ${report.layers} layer(s) · ${report.differences.size} raw differences", style = MaterialTheme.typography.titleSmall)
                if (report.differences.isEmpty()) Text("No raw differences.")
                else LazyColumn(Modifier.fillMaxWidth().heightIn(max = 240.dp).testTag("raw-differences")) {
                    items(report.differences) { delta ->
                        val location = if (delta.layer == null) "common" else "L${delta.layer} +${delta.layerRelativeOffset}"
                        Text("Body ${delta.bodyOffset} · $location · %02X → %02X".format(delta.before, delta.after), Modifier.padding(vertical = 5.dp), fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }
    }
}
