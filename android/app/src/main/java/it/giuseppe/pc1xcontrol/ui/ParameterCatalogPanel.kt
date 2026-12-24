package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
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
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.ParameterCatalog
import it.giuseppe.pc1xcontrol.pc1x.ExternalPatchPreview
import it.giuseppe.pc1xcontrol.pc1x.ExternalProposalState
import it.giuseppe.pc1xcontrol.pc1x.SoundRecipePreview
import it.giuseppe.pc1xcontrol.pc1x.OfflineEditSession
import it.giuseppe.pc1xcontrol.pc1x.CatalogReportObservationStatus
import it.giuseppe.pc1xcontrol.pc1x.ParameterCatalogReportAdapter
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionReport
import java.io.ByteArrayOutputStream
import java.io.InputStreamReader
import java.nio.charset.CodingErrorAction

@Composable
internal fun ParameterCatalogPanel(
    importedSession: OfflineEditSession? = null,
    inspectionReport: SoundInspectionReport? = null,
) {
    val context = LocalContext.current
    val fxCatalogJson = remember(context) {
        runCatching { context.assets.open("pc1x-program-common-fx-observed.json").bufferedReader(Charsets.UTF_8).use { it.readText() } }.getOrNull()
    }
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
    var evidenceFilter by rememberSaveable { mutableStateOf("All") }
    var osFilter by rememberSaveable { mutableStateOf("All") }
    var accessFilter by rememberSaveable { mutableStateOf("Read-only only") }
    var page by rememberSaveable { mutableStateOf(0) }
    var selected by rememberSaveable { mutableStateOf("") }
    var menu by remember { mutableStateOf(false) }
    var evidenceMenu by remember { mutableStateOf(false) }
    var osMenu by remember { mutableStateOf(false) }
    var accessMenu by remember { mutableStateOf(false) }
    var bank by rememberSaveable { mutableStateOf("") }
    var program by rememberSaveable { mutableStateOf("") }
    var selectedDoc by rememberSaveable { mutableStateOf("") }
    val filtered = catalog.search(query, category, evidenceFilter, osFilter, accessFilter)
    val pages = maxOf(1, (filtered.size + 5) / 6)
    val currentPage = page.coerceIn(0, pages - 1)
    val detail = catalog.candidates.firstOrNull { it.id == selected }
    val reportLayerCount = inspectionReport?.let {
        maxOf(it.program.layers.size, it.other?.layers?.size ?: 0)
    } ?: 0
    val importedLayerCount = importedSession?.program?.layers?.size ?: 0
    val layerCount = maxOf(
        importedLayerCount,
        reportLayerCount,
        if (importedLayerCount == 0 && reportLayerCount == 0) 4 else 0,
    )
    val visibleLayer = layer.coerceIn(1, layerCount)
    Column(Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("PROGRAM PARAMETERS", style = MaterialTheme.typography.headlineSmall)
        ExternalPatchPanel(catalog)
        Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), shape = RoundedCornerShape(14.dp)) {
            Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("READ ONLY · ${catalog.candidates.size} CANDIDATE FIELDS · 0 EDITABLE", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                if (importedSession == null) {
                    Text("Program not imported · current raw values UNKNOWN", style = MaterialTheme.typography.bodyMedium)
                } else {
                    Text(
                        "Local frame checksum ${if (importedSession.program.checksumValidated) "validated" else "not validated"} · ${importedSession.program.layers.size} layer(s)",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    Text("Program identity, model, OS and PC1X applicability remain UNKNOWN.", style = MaterialTheme.typography.bodySmall)
                }
                Text("PC2 observations are research evidence, not verified PC1X behavior. OS 1.01 offsets remain candidates; OS 2.02 is unknown.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        inspectionReport?.let { report ->
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant), shape = RoundedCornerShape(14.dp)) {
                Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("IMPORTED INSPECTION REPORT · REFERENCE ONLY", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text("${report.program.name} · ${report.program.model} · OS ${report.program.os} · ${report.program.format}")
                    Text("Source SHA-256: ${report.program.inputSha256}", style = MaterialTheme.typography.bodySmall)
                    report.program.provenance.forEach { Text("Provenance: $it", style = MaterialTheme.typography.bodySmall) }
                    Text("Report context is not a live Program readback or proof of the OS installed on the instrument.", style = MaterialTheme.typography.bodySmall)
                    if (report.other != null) {
                        Text("A comparison Program is also present; candidate details keep A and B separate.", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
        Text("LAYER", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        val breadcrumb = ParameterCatalogBreadcrumb.forCatalog(visibleLayer, category, detail?.id)
        Text(breadcrumb.programAndLayer, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
        Text(breadcrumb.algorithmAndBlock, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(breadcrumb.category, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(breadcrumb.candidate, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            (1..layerCount).forEach { n ->
                androidx.compose.material3.FilterChip(selected = visibleLayer == n, onClick = { layer = n; selected = "" }, label = { Text("$n") }, modifier = Modifier.weight(1f).testTag("catalog-layer-$n"))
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
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            Column(Modifier.weight(1f)) {
                OutlinedButton(onClick = { osMenu = true }, modifier = Modifier.fillMaxWidth()) { Text("OS: ${osFilter}", maxLines = 1) }
                DropdownMenu(expanded = osMenu, onDismissRequest = { osMenu = false }) {
                    listOf("All", "PC1X OS 1.01 report context", "PC1X OS 2.02 untested").forEach { value ->
                        DropdownMenuItem(text = { Text(value) }, onClick = { osFilter = value; page = 0; selected = ""; osMenu = false })
                    }
                }
            }
            Column(Modifier.weight(1f)) {
                OutlinedButton(onClick = { evidenceMenu = true }, modifier = Modifier.fillMaxWidth()) { Text("Evidence: $evidenceFilter", maxLines = 1) }
                DropdownMenu(expanded = evidenceMenu, onDismissRequest = { evidenceMenu = false }) {
                    listOf("All", "PC2 editor", "PC2 statistics", "PC1X device evidence tag", "No isolated PC1X write report").forEach { value ->
                        DropdownMenuItem(text = { Text(value) }, onClick = { evidenceFilter = value; page = 0; selected = ""; evidenceMenu = false })
                    }
                }
            }
            Column(Modifier.weight(1f)) {
                OutlinedButton(onClick = { accessMenu = true }, modifier = Modifier.fillMaxWidth()) { Text("Access: ${if (accessFilter == "All") "all" else if (accessFilter == "Writable only") "writable" else "read-only"}", maxLines = 1) }
                DropdownMenu(expanded = accessMenu, onDismissRequest = { accessMenu = false }) {
                    listOf("All", "Read-only only", "Writable only").forEach { value ->
                        DropdownMenuItem(text = { Text(value) }, onClick = { accessFilter = value; page = 0; selected = ""; accessMenu = false })
                    }
                }
            }
        }
        Text("Evidence tags describe source material; they do not grant write access. OS 1.01 is reported context, not inferred from bytes.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        val resultItems = filtered.drop(currentPage * 6).take(6)
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val sideBySide = maxWidth >= 900.dp && detail != null
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    if (sideBySide) {
                        CandidateResults(resultItems, selected, onSelect = { selected = it }, modifier = Modifier.weight(0.9f))
                        detail?.let { CandidateDetail(it, visibleLayer, importedSession, inspectionReport, modifier = Modifier.weight(1.1f)) }
                    } else if (detail == null) {
                        CandidateResults(resultItems, selected, onSelect = { selected = it }, modifier = Modifier.weight(1f))
                    } else {
                        CandidateDetail(detail, visibleLayer, importedSession, inspectionReport, modifier = Modifier.weight(1f))
                    }
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { page = currentPage - 1 }, enabled = currentPage > 0) { Text("PREVIOUS") }
                    OutlinedButton(onClick = { page = currentPage + 1 }, enabled = currentPage + 1 < pages) { Text("NEXT") }
                }
            }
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

@Composable
private fun CandidateResults(
    items: List<it.giuseppe.pc1xcontrol.pc1x.ParameterCandidate>,
    selected: String,
    onSelect: (String) -> Unit,
    modifier: Modifier = Modifier,
) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("CANDIDATES", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        items.forEach { candidate ->
            Card(
                onClick = { onSelect(candidate.id) },
                modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = if (selected == candidate.id) MaterialTheme.colorScheme.secondaryContainer else MaterialTheme.colorScheme.surface),
            ) {
                Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 9.dp)) {
                    Text(candidate.label, style = MaterialTheme.typography.titleSmall, maxLines = 1)
                    Text("${candidate.id}  ·  +${candidate.relativeOffset}  ·  UNVERIFIED / READ ONLY", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2)
                }
            }
        }
    }
}

@Composable
private fun CandidateDetail(
    candidate: it.giuseppe.pc1xcontrol.pc1x.ParameterCandidate,
    layer: Int,
    importedSession: OfflineEditSession?,
    inspectionReport: SoundInspectionReport?,
    modifier: Modifier = Modifier,
) {
    Card(modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)) {
        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("FIELD DETAILS · READ ONLY", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text(candidate.label, style = MaterialTheme.typography.titleLarge)
            Text("${candidate.id} · ${candidate.category} · Layer $layer", style = MaterialTheme.typography.bodyMedium)
            Text("Candidate body offsets: ${candidate.offsets[layer - 1].joinToString()} · layer +${candidate.relativeOffset} · width ${candidate.width} byte(s)")
            if (importedSession == null) {
                Text("Current raw: UNKNOWN · no Program imported", color = MaterialTheme.colorScheme.onSurfaceVariant)
            } else {
                val raw = remember(importedSession, candidate, layer) { importedSession.candidateRawBytes(candidate, layer) }
                if (raw == null) {
                    Text("Observed raw bytes: UNKNOWN · candidate coordinates unavailable or inconsistent for this frame", color = MaterialTheme.colorScheme.onSurfaceVariant)
                } else {
                    Text(
                        "Observed raw bytes: ${raw.bytes.joinToString(" ") { "%02X".format(it) }} · CANDIDATE RAW",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text("Body offsets: ${raw.bodyOffsets.joinToString()} · interpretation, units/range and PC1X applicability UNKNOWN")
                }
            }
            Text("Evidence: ${candidate.evidence.joinToString().ifBlank { "UNKNOWN" }}")
            Text("Device readback status: ${candidate.deviceReadbackStatus}")
            Text("Editing unavailable: ${candidate.missingProof}")
            Text("Ambiguity: ${candidate.ambiguity}")
            Text("Context: ${candidate.context}")
            Text("PC2 samples: ${candidate.samples}")
            CatalogReportObservations(candidate, layer, inspectionReport)
        }
    }
}

@Composable
private fun CatalogReportObservations(
    candidate: it.giuseppe.pc1xcontrol.pc1x.ParameterCandidate,
    layer: Int,
    report: SoundInspectionReport?,
) {
    if (report == null) return
    val observations = remember(candidate.id, candidate.width, layer, report) {
        ParameterCatalogReportAdapter.project(candidate, layer, report)
    }
    Text("REPORT VALUES · RAW REFERENCE ONLY", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
    if (observations.isEmpty()) {
        Text("No inspection report selected.")
        return
    }
    observations.forEach { observation ->
        Column(
            Modifier.fillMaxWidth().testTag("catalog-report-${candidate.id}-layer-$layer-${observation.role}"),
            verticalArrangement = Arrangement.spacedBy(3.dp),
        ) {
            Text("${observation.role} · ${observation.programName} · ${observation.model} · OS ${observation.os}")
            Text("Report layer ${observation.layerNumber} · ${observation.format} · Source SHA-256 ${observation.inputSha256}",
                style = MaterialTheme.typography.bodySmall)
            observation.provenance.forEach { Text("Report provenance: $it", style = MaterialTheme.typography.bodySmall) }
            when (observation.status) {
                CatalogReportObservationStatus.RAW_OBSERVED -> {
                    val hex = observation.rawValue!!.toString(16).uppercase().padStart(candidate.width * 2, '0')
                    Text("Reported raw: 0x$hex · interpretation UNKNOWN")
                }
                else -> Text("${observation.status.name.replace('_', ' ')} · ${observation.reason ?: "UNKNOWN"}")
            }
            Text("Interpretation: ${observation.interpretationReason}", style = MaterialTheme.typography.bodySmall)
            Text("Edit domain: ${observation.editingDomainReason}", style = MaterialTheme.typography.bodySmall)
            Text("Evidence needed: ${observation.evidenceNeeded}", style = MaterialTheme.typography.bodySmall)
            observation.rawEvidence.forEach { Text("Raw evidence: $it", style = MaterialTheme.typography.bodySmall) }
            observation.references.forEach { reference ->
                Text("Report reference (${reference.type.wire}): ${reference.source} · ${reference.scope}",
                    style = MaterialTheme.typography.bodySmall)
            }
            Text("This value comes from the imported report, not the local frame or a live device readback.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun ExternalPatchPanel(catalog: ParameterCatalog) {
    var open by remember { mutableStateOf(false) }
    var proposal by remember { mutableStateOf("") }
    var previewState by remember { mutableStateOf(ExternalProposalState()) }
    val result = previewState.patchReport
    val recipeResult = previewState.recipeReport
    val snapshot = previewState.snapshot
    val clipboard = LocalClipboardManager.current
    val context = LocalContext.current
    var fileStatus by remember { mutableStateOf("") }
    val openSnapshot = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            val loaded = runCatching {
                val bytes = context.contentResolver.openInputStream(uri)?.use { input ->
                    val out = ByteArrayOutputStream(); val buffer = ByteArray(512)
                    while (true) { val n = input.read(buffer); if (n < 0) break; require(out.size() + n <= 1500); out.write(buffer, 0, n) }
                    out.toByteArray()
                } ?: error("File unavailable")
                ExternalPatchPreview.Snapshot.fromFrame(bytes, catalog)
            }
            loaded.onSuccess {
                previewState = previewState.withSnapshot(it)
                fileStatus = "Local snapshot loaded; OS and Program identity unverified"
            }.onFailure {
                previewState = previewState.withSnapshot(null)
                fileStatus = "Invalid or unsupported local snapshot"
            }
        }
    }
    val openFile = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            val imported = runCatching {
                context.contentResolver.openInputStream(uri)?.let { input ->
                    InputStreamReader(input, Charsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT))
                }?.buffered()?.use { reader ->
                    val text = StringBuilder(); val buffer = CharArray(1024)
                    while (true) {
                        val count = reader.read(buffer); if (count < 0) break
                        require(text.length + count <= 65536) { "File too large" }
                        text.append(buffer, 0, count)
                    }
                    text.toString()
                } ?: error("File unavailable")
            }
            imported.onSuccess { proposal = it; previewState = previewState.clearPreviews(); fileStatus = "File loaded locally" }
                .onFailure { proposal = ""; previewState = previewState.clearPreviews(); fileStatus = "Unable to load file or file too large" }
        }
    }
    val saveFile = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri != null) {
            fileStatus = runCatching {
                context.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use {
                    it.write(ExternalPatchPreview.registryText(catalog, snapshot))
                } ?: error("File unavailable")
                "Registry metadata saved locally"
            }.getOrElse { "Unable to save registry metadata" }
        }
    }
    var pendingRawSnapshot by remember { mutableStateOf<String?>(null) }
    val saveRawSnapshotFile = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        val content = pendingRawSnapshot
        pendingRawSnapshot = null
        if (uri != null && content != null) {
            fileStatus = runCatching {
                context.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use {
                    it.write(content)
                } ?: error("File unavailable")
                "Read-only raw observations saved to the chosen destination"
            }.getOrElse { "Unable to save raw observations" }
        }
    }
    var pendingPreflightReport by remember { mutableStateOf<String?>(null) }
    val savePreflightReportFile =
        rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
            val content = pendingPreflightReport
            pendingPreflightReport = null
            if (uri != null && content != null) {
                fileStatus = runCatching {
                    context.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use {
                        it.write(content)
                    } ?: error("File unavailable")
                    "Blocked recipe preflight report saved to the chosen destination"
                }.getOrElse { "Unable to save recipe preflight report" }
            }
        }
    OutlinedButton(onClick = { open = !open }) { Text(if (open) "Close external proposal" else "External JSON proposal") }
    if (open) {
        Text("Offline preview only. No changes can be applied. Share exported metadata only if you choose.")
        Text("The separate raw snapshot export contains bytes at unverified candidate offsets. Clipboard contents or chosen file destinations may sync; share only intentionally.")
        Text(if (snapshot == null) "Local snapshot: none" else "Local snapshot: checksum verified · ${snapshot!!.layers} layers · OS and identity UNKNOWN")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { openSnapshot.launch(arrayOf("application/octet-stream", "*/*")) }) { Text("Open local snapshot") }
            OutlinedButton(onClick = { previewState = previewState.withSnapshot(null) }) { Text("Clear snapshot") }
        }
        OutlinedButton(onClick = { clipboard.setText(AnnotatedString(ExternalPatchPreview.registryText(catalog, snapshot))) }) {
            Text("Copy read-only registry metadata")
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(
                enabled = snapshot != null,
                onClick = {
                    runCatching { snapshot?.rawObservationText() ?: error("No local snapshot") }
                        .onSuccess { clipboard.setText(AnnotatedString(it)); fileStatus = "Raw snapshot copied by request" }
                        .onFailure { fileStatus = "Unable to create raw snapshot" }
                },
            ) { Text("Copy candidate raw snapshot") }
            OutlinedButton(
                enabled = snapshot != null,
                onClick = {
                    runCatching { snapshot?.rawObservationText() ?: error("No local snapshot") }
                        .onSuccess { pendingRawSnapshot = it; saveRawSnapshotFile.launch("pc1x-read-only-observations.json") }
                        .onFailure { fileStatus = "Unable to create raw snapshot" }
                },
            ) { Text("Save candidate raw snapshot") }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = { openFile.launch(arrayOf("application/json", "text/plain")) }) { Text("Open JSON") }
            OutlinedButton(onClick = { saveFile.launch("pc1x-registry.json") }) { Text("Save registry") }
        }
        if (fileStatus.isNotEmpty()) Text(fileStatus)
        OutlinedTextField(value = proposal, onValueChange = {
            if (it.length <= 65536) { proposal = it; previewState = previewState.clearPreviews() }
        },
            label = { Text("Paste patch or research recipe JSON") }, modifier = Modifier.fillMaxWidth(), maxLines = 6)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = {
                previewState = previewState.copy(
                    patchReport = ExternalPatchPreview.inspect(proposal, catalog, previewState.snapshot),
                    recipeReport = null,
                )
            }) { Text("Preview dry-run patch") }
            OutlinedButton(onClick = {
                previewState = previewState.copy(
                    patchReport = null,
                    recipeReport = SoundRecipePreview.inspect(proposal, catalog, previewState.snapshot, fxCatalogJson),
                )
            }) { Text("Preview research recipe") }
            OutlinedButton(onClick = { proposal = ""; previewState = previewState.clearPreviews() }) { Text("Clear") }
        }
        result?.let { report ->
            Text("NOT APPLICABLE · no changes sent or staged", color = MaterialTheme.colorScheme.error)
            report.findings.forEach { Text(it) }
            report.changes.forEach { change ->
                Text("${change.id} · layer index ${change.layer} · expected ${change.expected} → proposed ${change.proposed}")
                Text(change.findings.joinToString(" · "))
            }
        }
        recipeResult?.let { report ->
            OutlinedButton(
                onClick = {
                    runCatching { SoundRecipePreview.preflightReportText(report) }
                        .onSuccess {
                            pendingPreflightReport = it
                            savePreflightReportFile.launch("pc1x-sound-recipe-preflight.json")
                        }
                        .onFailure { fileStatus = "Unable to create recipe preflight report" }
                },
                modifier = Modifier.testTag("save-recipe-preflight-report"),
            ) { Text("Save blocked preflight JSON") }
            Text(
                "The chosen report includes parameter IDs, statuses and proof needs only; it omits recipe values and raw bytes.",
                style = MaterialTheme.typography.bodySmall,
            )
            if (!report.canPreview) {
                Text("INVALID / UNSUPPORTED RESEARCH RECIPE · no plan created", color = MaterialTheme.colorScheme.error)
                report.errors.forEach { Text(it) }
            } else {
                Text("RESEARCH ONLY · NOT APPLICABLE · no changes staged", color = MaterialTheme.colorScheme.error)
                Text("Recipe: ${report.name} · claimed OS ${report.osVersionClaim} (unverified)")
                report.description?.takeIf { it.isNotBlank() }?.let { Text(it) }
                Text("OS, values, evidence, and metadata are unverified recipe claims; this preview establishes structure only.")
                if (report.schemaVersion == "0.1") {
                    if (report.referenceFrameSha256 == null) {
                        Text("No local raw-reference snapshot selected; no current-value comparison or diff.")
                    } else {
                        Text("Separate local raw-reference frame · ${report.referenceFrameLayers} layer(s) · SHA-256 ${report.referenceFrameSha256}")
                        Text("This frame is not bound to the recipe source. The recipe has no per-parameter layer scope; no semantic or raw comparison/diff is performed.")
                    }
                } else {
                    Text(
                        "Recipe source frame claim · SHA-256 ${report.sourceProgramSha256} · " +
                            "${report.sourceProgramLayers} layer(s)",
                    )
                    Text(
                        if (report.referenceFrameSha256 == null) {
                            "Local snapshot SHA-256 · none selected"
                        } else {
                            "Local snapshot · ${report.referenceFrameLayers} layer(s) · SHA-256 ${report.referenceFrameSha256}"
                        },
                    )
                    Text(
                        when (report.frameBindingStatus) {
                            SoundRecipePreview.FrameBindingStatus.NO_LOCAL_SNAPSHOT ->
                                "Frame binding unavailable · no local snapshot; no raw bytes attributed."
                            SoundRecipePreview.FrameBindingStatus.FRAME_HASH_MISMATCH ->
                                "Frame binding rejected · SHA-256 mismatch; no raw bytes attributed."
                            SoundRecipePreview.FrameBindingStatus.LAYER_COUNT_MISMATCH ->
                                "Frame binding rejected · layer-count mismatch; no raw bytes attributed."
                            SoundRecipePreview.FrameBindingStatus.MATCHED_FRAME_BYTES_ONLY ->
                                "Frame SHA-256 and layer count match · byte identity only; Program identity, OS, semantics and editability remain UNKNOWN."
                            SoundRecipePreview.FrameBindingStatus.UNBOUND_RECIPE_V01, null ->
                                "Frame binding unavailable."
                        },
                    )
                    Text("No recipe-value comparison, semantic/raw diff, or staging is performed.")
                }
                if (report.parameters.isEmpty()) Text("No parameter entries in this recipe.")
                report.parameters.forEach { parameter ->
                    Text("${parameter.id} · supplied value ${parameter.suppliedValue}")
                    Text("evidence_status claim: ${parameter.evidenceStatusClaim} · ${parameter.catalogStatus}")
                    parameter.proofNeeded?.let { Text("Catalog evidence still required: $it") }
                    when (parameter.rawReferenceStatus) {
                        SoundRecipePreview.RawReferenceStatus.NO_LOCAL_SNAPSHOT ->
                            Text("Raw reference: none selected · value and source relation UNKNOWN")
                        SoundRecipePreview.RawReferenceStatus.UNKNOWN_RECIPE_ID ->
                            Text("Raw reference: unavailable · unknown recipe ID remains unmapped")
                        SoundRecipePreview.RawReferenceStatus.PROGRAM_COMMON_RESEARCH_ONLY ->
                            Text("Program-common observation only · no raw or value attribution; context and editability unverified")
                        SoundRecipePreview.RawReferenceStatus.NO_CANDIDATE_OBSERVATION ->
                            Text("Raw reference: no candidate observation for this ID in the selected frame")
                        SoundRecipePreview.RawReferenceStatus.UNBOUND_CANDIDATE_ID_ONLY ->
                            parameter.localRawReferences.forEach { reference ->
                                Text(
                                    "Unbound local candidate raw reference · layer ${reference.layerNumber} · " +
                                        "body offsets ${reference.bodyOffsets.joinToString()} · ${reference.bytesHex} · " +
                                        "not a recipe source value; no comparison",
                                )
                            }
                        SoundRecipePreview.RawReferenceStatus.FRAME_HASH_MISMATCH ->
                            Text("Candidate raw not attributed · recipe source SHA-256 does not match the selected frame")
                        SoundRecipePreview.RawReferenceStatus.LAYER_COUNT_MISMATCH ->
                            Text("Candidate raw not attributed · recipe and selected-frame layer counts differ")
                        SoundRecipePreview.RawReferenceStatus.RECIPE_LAYER_NOT_PRESENT ->
                            Text("Candidate raw unavailable · recipe-declared layer index ${parameter.layerIndex} is outside its declared source layer count")
                        SoundRecipePreview.RawReferenceStatus.BOUND_CANDIDATE_RAW_LAYER ->
                            parameter.localRawReferences.forEach { reference ->
                                Text(
                                    "Candidate raw · recipe layer index ${parameter.layerIndex} · " +
                                        "frame layer ${reference.layerNumber} · body offsets ${reference.bodyOffsets.joinToString()} · " +
                                        "${reference.bytesHex} · SHA-256 binding proves byte identity only; not a semantic value",
                                )
                            }
                    }
                }
            }
        }
    }
}
