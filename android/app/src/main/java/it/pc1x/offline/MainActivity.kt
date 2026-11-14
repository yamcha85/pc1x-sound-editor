package it.pc1x.offline

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { Surface { OfflineViewer() } } }
    }
}

@Composable fun OfflineViewer(state: ViewerState = remember { SyntheticRepository().load() }) {
    val programs = state.programs
    var selectedProgram by remember { mutableIntStateOf(0) }
    var selectedLayer by remember { mutableIntStateOf(0) }
    val program = programs.getOrNull(selectedProgram)
    val layer = program?.layers?.getOrNull(selectedLayer)
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val wide = maxWidth >= 840.dp
        Column(Modifier.fillMaxSize().padding(12.dp)) {
            Text("PC1X — offline synthetic viewer", style = MaterialTheme.typography.headlineSmall)
            Text("Synthetic data only. PC2 sample labels are not verified on PC1X. OS 2.02 unknown.", style = MaterialTheme.typography.bodyMedium)
            state.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            if (wide) {
                Row(Modifier.weight(1f)) {
                    Browser(programs, selectedProgram, selectedLayer, { selectedProgram = it; selectedLayer = 0 }, { selectedLayer = it }, Modifier.weight(0.35f))
                    Details(layer, Modifier.weight(0.65f))
                }
            } else {
                Browser(programs, selectedProgram, selectedLayer, { selectedProgram = it; selectedLayer = 0 }, { selectedLayer = it }, Modifier.fillMaxWidth())
                Details(layer, Modifier.weight(1f))
            }
        }
    }
}

@Composable private fun Browser(programs: List<Program>, selected: Int, layer: Int, onProgram: (Int) -> Unit, onLayer: (Int) -> Unit, modifier: Modifier = Modifier) {
    Column(modifier.padding(8.dp)) {
        Text("Programs", style = MaterialTheme.typography.titleMedium)
        if (programs.isEmpty()) Text("No programs available")
        programs.forEachIndexed { i, program ->
            TextButton(onClick = { onProgram(i) }, modifier = Modifier.fillMaxWidth()) { Text((if (i == selected) "● " else "") + program.name) }
        }
        Text("Layers", style = MaterialTheme.typography.titleMedium)
        Row {
            programs.getOrNull(selected)?.layers?.forEachIndexed { i, item ->
                TextButton(onClick = { onLayer(i) }) { Text((if (i == layer) "● " else "") + item.number) }
            }
        }
    }
}

@Composable private fun Details(layer: Layer?, modifier: Modifier = Modifier) {
    if (layer == null) {
        Text("No layer selected", modifier.padding(8.dp))
        return
    }
    LazyColumn(modifier.padding(8.dp).testTag("fields")) {
        item { Text("Layer ${layer.number}", style = MaterialTheme.typography.titleLarge) }
        items(layer.fields) { field ->
            Card(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                Column(Modifier.padding(12.dp)) {
                    Text(field.name, style = MaterialTheme.typography.titleMedium)
                    Text("Raw ${field.rawHex} · layer +${field.offset} · body ${layer.baseOffset + field.offset}")
                    Text("Evidence: ${field.tier}")
                    Text(field.sample?.let { "PC2 sample: $it" } ?: "Interpretation: unknown")
                }
            }
        }
    }
}
