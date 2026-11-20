package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.ParameterCatalog

@Composable
internal fun ParameterCatalogPanel() {
    val context = LocalContext.current
    val result = remember {
        runCatching { context.assets.open("parameter_catalog.json").bufferedReader(Charsets.UTF_8).use { ParameterCatalog.parse(it.readText()) } }
    }
    val catalog = result.getOrNull()
    if (catalog == null) {
        Text("Parameter catalog unavailable; editing remains disabled.", color = MaterialTheme.colorScheme.error)
        return
    }
    var layer by rememberSaveable { mutableStateOf(1) }
    var query by rememberSaveable { mutableStateOf("") }
    var category by rememberSaveable { mutableStateOf("All") }
    var page by rememberSaveable { mutableStateOf(0) }
    var selected by rememberSaveable { mutableStateOf("") }
    var menu by remember { mutableStateOf(false) }
    var bank by rememberSaveable { mutableStateOf("") }
    var program by rememberSaveable { mutableStateOf("") }
    var selectedDoc by rememberSaveable { mutableStateOf("") }
    val filtered = catalog.search(query, category)
    val pages = maxOf(1, (filtered.size + 5) / 6)
    val currentPage = page.coerceIn(0, pages - 1)
    val detail = catalog.candidates.firstOrNull { it.id == selected }
    Column(Modifier.fillMaxWidth().padding(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("PROGRAM / LAYER / PARAMETERS", style = MaterialTheme.typography.titleLarge)
        Text("Program: not imported · raw values UNKNOWN. All ${catalog.candidates.size} candidate fields are read-only; 0 editable.")
        Text("PC2 observations are research evidence, not verified PC1X sound behavior. OS 1.01 alignment is candidate; OS 2.02 UNKNOWN.")
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            (1..4).forEach { n ->
                TextButton(onClick = { layer = n }) { Text(if (n == layer) "Layer $n ●" else "Layer $n") }
            }
        }
        OutlinedTextField(value = query, onValueChange = { query = it; page = 0; selected = "" },
            label = { Text("Search ID, name or category") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Column {
                OutlinedButton(onClick = { menu = true }) { Text("Category: $category") }
                DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                    (listOf("All") + catalog.candidates.map { it.category }.distinct().sorted()).forEach { name ->
                        DropdownMenuItem(text = { Text(name) }, onClick = { category = name; page = 0; selected = ""; menu = false })
                    }
                }
            }
            Text("${filtered.size} fields · page ${currentPage + 1}/$pages", modifier = Modifier.padding(top = 14.dp))
        }
        if (detail == null) {
            filtered.drop(currentPage * 6).take(6).forEach { p ->
                TextButton(onClick = { selected = p.id }, modifier = Modifier.fillMaxWidth()) {
                    Text("${p.label}  ·  ${p.id}  ·  +${p.relativeOffset}  ·  UNKNOWN  ·  read-only")
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { page = currentPage - 1 }, enabled = currentPage > 0) { Text("Previous") }
                OutlinedButton(onClick = { page = currentPage + 1 }, enabled = currentPage + 1 < pages) { Text("Next") }
            }
        } else {
            TextButton(onClick = { selected = "" }) { Text("← Back to results") }
            Text(detail.label, style = MaterialTheme.typography.titleMedium)
            Text("ID: ${detail.id} · Category: ${detail.category} · Layer $layer")
            Text("Candidate body offset(s): ${detail.offsets[layer - 1].joinToString()} · layer +${detail.relativeOffset} · width ${detail.width} byte(s)")
            Text("Current raw: UNKNOWN · PC1X units/range: UNKNOWN · candidate_read_only")
            Text("Evidence: ${detail.evidence.joinToString().ifBlank { "UNKNOWN" }}")
            Text("Editing unavailable / missing proof: ${detail.missingProof}")
            Text("Ambiguity: ${detail.ambiguity}")
            Text("Evidence context (PC2 / PC1X): ${detail.context}")
            Text("PC2 samples only: ${detail.samples}")
        }
        Text("DOCUMENTED CONTROLS — separate from binary candidates", style = MaterialTheme.typography.titleMedium)
        Text("Generic controls: documented controller range only; actual Program value and DSP effect are UNKNOWN.")
        catalog.genericControls().forEach { control ->
            TextButton(onClick = { selectedDoc = if (selectedDoc == control.id) "" else control.id }) {
                Text("${control.label} · ${control.id}")
            }
            if (selectedDoc == control.id) Text(control.detail)
        }
        Text("Factory assignments: select an exact numeric bank and a three-digit Program. No fallback to User or other banks.")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(bank, { bank = it }, label = { Text("Factory bank") }, singleLine = true, modifier = Modifier.weight(1f))
            OutlinedTextField(program, { program = it }, label = { Text("Program (000)") }, singleLine = true, modifier = Modifier.weight(1f))
        }
        val valid = bank.toIntOrNull()?.let { it >= 0 } == true && program.matches(Regex("[0-9]{3}"))
        if (!valid) Text("Enter a valid factory context to display exact assignments.")
        else {
            val matches = catalog.factoryControls(bank.toIntOrNull(), program)
            if (matches.isEmpty()) Text("No documented exact assignment for this context; this does not prove no controls exist.")
            matches.forEach { control ->
                TextButton(onClick = { selectedDoc = if (selectedDoc == control.id) "" else control.id }) {
                    Text("${control.label} · ${control.id}")
                }
                if (selectedDoc == control.id) Text(control.detail)
            }
        }
    }
}
