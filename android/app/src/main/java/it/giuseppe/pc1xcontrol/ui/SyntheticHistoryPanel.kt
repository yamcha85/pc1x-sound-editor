package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.SyntheticDraftHistory

@Composable
internal fun SyntheticHistoryPanel() {
    val model = remember { SyntheticDraftHistory() }
    var shown by remember { mutableStateOf(false) }
    var revision by remember { mutableIntStateOf(0) }
    var a by remember { mutableLongStateOf(0L) }
    var b by remember { mutableLongStateOf(0L) }
    // Incrementing revision asks Compose to re-read the in-memory model after actions.
    @Suppress("UNUSED_VARIABLE") val refresh = revision
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("OFFLINE SIMULATION · SYNTHETIC DRAFTS", style = MaterialTheme.typography.titleMedium)
            Text("Toy values only; not PC1X parameters. Nothing is saved or sent.", style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = { shown = !shown }) { Text(if (shown) "HIDE SIMULATION" else "OPEN SIMULATION") }
            if (shown) {
                val current = model.current
                Text("Version ${current.id} · ${current.origin} · SHA-256 ${current.digest.take(12)}…")
                Text("Synthetic slots: ${current.values.joinToString(" / ")}")
                Row(Modifier.fillMaxWidth()) {
                    TextButton(onClick = { model.setSlot(0, (current.values[0] + 1) % 10); revision++ }, modifier = Modifier.weight(1f)) { Text("CHANGE SLOT 1") }
                    TextButton(onClick = { model.setSlot(1, (current.values[1] + 1) % 10); revision++ }, modifier = Modifier.weight(1f)) { Text("CHANGE SLOT 2") }
                }
                Row(Modifier.fillMaxWidth()) {
                    TextButton(onClick = { model.undo(); revision++ }, enabled = model.canUndo, modifier = Modifier.weight(1f)) { Text("UNDO") }
                    TextButton(onClick = { model.redo(); revision++ }, enabled = model.canRedo, modifier = Modifier.weight(1f)) { Text("REDO") }
                    TextButton(onClick = { model.reset(); revision++ }, modifier = Modifier.weight(1f)) { Text("RESET") }
                }
                val ids = model.snapshots.map { it.id }
                val safeA = if (a in ids) a else current.id
                val safeB = if (b in ids) b else current.id
                Text("Choose A and B from retained versions (maximum ${SyntheticDraftHistory.MAX_REVISIONS}).")
                model.snapshots.forEach { snapshot ->
                    Row(Modifier.fillMaxWidth()) {
                        Text("v${snapshot.id} · ${snapshot.digest.take(8)}", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = { a = snapshot.id }) { Text(if (safeA == snapshot.id) "A ✓" else "A") }
                        TextButton(onClick = { b = snapshot.id }) { Text(if (safeB == snapshot.id) "B ✓" else "B") }
                        TextButton(onClick = { model.restore(snapshot.id); revision++ }) { Text("RESTORE") }
                    }
                }
                val differences = model.compare(safeA, safeB)
                Text("A v$safeA → B v$safeB: ${differences.size} synthetic difference(s)")
                differences.forEach { Text("Slot ${it.slot + 1}: ${it.before} → ${it.after}") }
            }
        }
    }
}
