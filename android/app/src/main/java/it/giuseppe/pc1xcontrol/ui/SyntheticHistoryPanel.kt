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
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.SyntheticDraftHistory
import it.giuseppe.pc1xcontrol.pc1x.SyntheticArchiveRepository
import it.giuseppe.pc1xcontrol.pc1x.AndroidSyntheticArchiveStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
internal fun SyntheticHistoryPanel() {
    var model by remember { mutableStateOf(SyntheticDraftHistory()) }
    val context = LocalContext.current
    val repo = remember(context) { SyntheticArchiveRepository(AndroidSyntheticArchiveStore(context.applicationContext)) }
    val scope = rememberCoroutineScope()
    var busy by remember { mutableStateOf(true) }
    var status by remember { mutableStateOf("Starting a new synthetic session…") }
    fun loadArchive() {
        if (busy) return
        busy = true
        scope.launch {
            val result = withContext(Dispatchers.IO) { repo.load() }
            when (result) {
                is SyntheticArchiveRepository.Load.Found -> { model = result.history; status = "Saved simulation loaded." }
                SyntheticArchiveRepository.Load.Missing -> status = "New session: no saved simulation."
                SyntheticArchiveRepository.Load.Corrupt -> status = "Saved simulation is corrupted; current session unchanged."
                SyntheticArchiveRepository.Load.Unsupported -> status = "Saved simulation version unsupported; current session unchanged."
                SyntheticArchiveRepository.Load.Unavailable -> status = "Private simulation storage unavailable."
            }
            busy = false
        }
    }
    LaunchedEffect(repo) {
        val result = withContext(Dispatchers.IO) { repo.load() }
        when (result) {
            is SyntheticArchiveRepository.Load.Found -> { model = result.history; status = "Saved simulation restored." }
            SyntheticArchiveRepository.Load.Missing -> status = "New session: no saved simulation."
            SyntheticArchiveRepository.Load.Corrupt -> status = "Saved simulation is corrupted; starting a new session."
            SyntheticArchiveRepository.Load.Unsupported -> status = "Saved simulation version unsupported; starting a new session."
            SyntheticArchiveRepository.Load.Unavailable -> status = "Private simulation storage unavailable."
        }
        busy = false
    }
    var shown by remember { mutableStateOf(false) }
    var revision by remember { mutableIntStateOf(0) }
    var a by remember { mutableLongStateOf(0L) }
    var b by remember { mutableLongStateOf(0L) }
    // Incrementing revision asks Compose to re-read the in-memory model after actions.
    @Suppress("UNUSED_VARIABLE") val refresh = revision
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("OFFLINE SIMULATION · SYNTHETIC DRAFTS", style = MaterialTheme.typography.titleMedium)
            Text("Toy values only; not PC1X parameters. Only this simulation may be saved privately; nothing is sent.", style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = { shown = !shown }) { Text(if (shown) "HIDE SIMULATION" else "OPEN SIMULATION") }
            if (shown) {
                Text(status, style = MaterialTheme.typography.bodySmall)
                Row(Modifier.fillMaxWidth()) {
                    TextButton(enabled = !busy, modifier = Modifier.weight(1f), onClick = {
                        busy = true
                        val captured = model
                        scope.launch {
                            val result = withContext(Dispatchers.IO) { runCatching { repo.save(captured) } }
                            status = if (result.isSuccess) "Synthetic simulation saved privately." else "Save failed; previous archive retained."
                            busy = false
                        }
                    }) { Text("SAVE") }
                    TextButton(enabled = !busy, modifier = Modifier.weight(1f), onClick = { loadArchive() }) { Text("LOAD") }
                    TextButton(enabled = !busy, modifier = Modifier.weight(1f), onClick = {
                        busy = true
                        scope.launch {
                            val result = withContext(Dispatchers.IO) { runCatching { repo.delete() } }
                            status = if (result.isSuccess) "Saved simulation deleted; current session unchanged." else "Delete failed."
                            busy = false
                        }
                    }) { Text("DELETE") }
                }
                val current = model.current
                Text("Version ${current.id} · ${current.origin} · SHA-256 ${current.digest.take(12)}…")
                Text("Synthetic slots: ${current.values.joinToString(" / ")}")
                Row(Modifier.fillMaxWidth()) {
                    TextButton(enabled = !busy, onClick = { model.setSlot(0, (current.values[0] + 1) % 10); revision++ }, modifier = Modifier.weight(1f)) { Text("CHANGE SLOT 1") }
                    TextButton(enabled = !busy, onClick = { model.setSlot(1, (current.values[1] + 1) % 10); revision++ }, modifier = Modifier.weight(1f)) { Text("CHANGE SLOT 2") }
                }
                Row(Modifier.fillMaxWidth()) {
                    TextButton(onClick = { model.undo(); revision++ }, enabled = !busy && model.canUndo, modifier = Modifier.weight(1f)) { Text("UNDO") }
                    TextButton(onClick = { model.redo(); revision++ }, enabled = !busy && model.canRedo, modifier = Modifier.weight(1f)) { Text("REDO") }
                    TextButton(enabled = !busy, onClick = { model.reset(); revision++ }, modifier = Modifier.weight(1f)) { Text("RESET") }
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
                        TextButton(enabled = !busy, onClick = { model.restore(snapshot.id); revision++ }) { Text("RESTORE") }
                    }
                }
                val differences = model.compare(safeA, safeB)
                Text("A v$safeA → B v$safeB: ${differences.size} synthetic difference(s)")
                differences.forEach { Text("Slot ${it.slot + 1}: ${it.before} → ${it.after}") }
            }
        }
    }
}
