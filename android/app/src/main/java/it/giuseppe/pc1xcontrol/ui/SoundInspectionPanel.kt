package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.InspectionDifference
import it.giuseppe.pc1xcontrol.pc1x.InspectionLayer
import it.giuseppe.pc1xcontrol.pc1x.InspectionProgram
import it.giuseppe.pc1xcontrol.pc1x.InspectionReferenceClass
import it.giuseppe.pc1xcontrol.pc1x.InspectionSection
import it.giuseppe.pc1xcontrol.pc1x.InspectionStatus
import it.giuseppe.pc1xcontrol.pc1x.InspectionValue
import it.giuseppe.pc1xcontrol.pc1x.InspectionVersion
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionField
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionReport
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionState

@Composable
internal fun SoundInspectionPanel(
    state: SoundInspectionState,
    loading: Boolean,
    onOpen: () -> Unit,
    onBack: () -> Unit,
) {
    Surface(Modifier.fillMaxWidth().testTag("sound-inspector"), shape = MaterialTheme.shapes.large,
        color = MaterialTheme.colorScheme.surfaceVariant) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Ispezione timbro", style = MaterialTheme.typography.titleLarge)
            Text("Sola lettura · rapporto importato, provenienza dichiarata",
                style = MaterialTheme.typography.bodyMedium)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = onBack, modifier = Modifier.weight(1f)) { Text("Parametri") }
                OutlinedButton(onClick = onOpen, enabled = !loading, modifier = Modifier.weight(1f)) {
                    Text("Apri rapporto JSON")
                }
            }
            if (loading) Text("Lettura del rapporto…", style = MaterialTheme.typography.bodySmall)
            state.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.testTag("inspection-error")) }
            state.report?.let { InspectionReportContent(it) }
        }
    }
}

@Composable
private fun InspectionReportContent(report: SoundInspectionReport) {
    var showOther by remember(report) { mutableStateOf(false) }
    var showComparison by remember(report) { mutableStateOf(false) }
    var layerNumber by remember(report) { mutableIntStateOf(1) }
    var changedOnly by remember(report) { mutableStateOf(false) }
    val right = report.other
    val current = if (showOther && right != null) right else report.program
    val layer = current.layers.firstOrNull { it.number == layerNumber } ?: current.layers.last()
    val maxLayer = if (showComparison && right != null) maxOf(report.program.layers.size, right.layers.size)
                   else current.layers.size
    val displayedLayer = layerNumber.coerceAtMost(maxLayer)
    val extended = report.version != InspectionVersion.V1

    when (report.version) {
        InspectionVersion.V1 -> Unit
        InspectionVersion.V2 -> Text("Rapporto v2 · 18 campi per layer", style = MaterialTheme.typography.bodyMedium)
        InspectionVersion.V3 -> Text("Rapporto v3 · 35 campi per layer", style = MaterialTheme.typography.bodyMedium)
    }

    if (right != null) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(selected = !showComparison, onClick = {
                showComparison = false
                layerNumber = layer.number
            }, label = { Text("Profilo") }, modifier = Modifier.testTag("inspection-profile"))
            FilterChip(selected = showComparison, onClick = { showComparison = true },
                label = { Text("Confronto") }, modifier = Modifier.testTag("inspection-comparison"))
        }
        if (!showComparison) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = !showOther, onClick = {
                    showOther = false
                    layerNumber = layerNumber.coerceAtMost(report.program.layers.size)
                }, label = { Text("Program A") }, modifier = Modifier.testTag("inspection-program-a"))
                FilterChip(selected = showOther, onClick = {
                    showOther = true
                    layerNumber = layerNumber.coerceAtMost(right.layers.size)
                }, label = { Text("Program B") }, modifier = Modifier.testTag("inspection-program-b"))
            }
        }
    }

    if (showComparison && right != null) {
        Text("${report.program.name} / ${right.name}", style = MaterialTheme.typography.titleMedium)
        if (listOf(report.program, right).any { it.model == "UNKNOWN" || it.os == "UNKNOWN" }) {
            Text("Contesto UNKNOWN · confronto limitato ai valori raw.", style = MaterialTheme.typography.bodySmall)
        }
    } else {
        InspectionProgramHeader(current)
    }
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        for (number in 1..maxLayer) {
            FilterChip(selected = displayedLayer == number, onClick = { layerNumber = number },
                label = { Text("Layer $number") }, modifier = Modifier.testTag("inspection-layer-$number"))
        }
    }
    if (showComparison && right != null) {
        InspectionComparison(report.differences, displayedLayer, changedOnly, { changedOnly = it }, extended)
    } else {
        InspectionLayerFields(layer, extended)
    }
}

@Composable
private fun InspectionProgramHeader(program: InspectionProgram) {
    Text(program.name, style = MaterialTheme.typography.titleMedium, modifier = Modifier.testTag("inspection-program-name"))
    Text("${program.model} · OS ${program.os}", style = MaterialTheme.typography.bodyMedium)
    val format = when (program.format) {
        "pinned_pc1_os101_primary_compact" -> "Primary compatto OS 1.01"
        "pinned_pc1_os202_primary_compact" -> "Primary compatto OS 2.02"
        else -> "Form 1 espanso"
    }
    Text("Formato dichiarato: $format", style = MaterialTheme.typography.bodySmall)
    Text("Fonte dichiarata: ${program.provenance.joinToString(" · ")}", style = MaterialTheme.typography.bodySmall)
}

@Composable
private fun InspectionLayerFields(layer: InspectionLayer, extended: Boolean) {
    Text("Valori raw del layer ${layer.number}", style = MaterialTheme.typography.titleSmall)
    val sections = if (extended) InspectionSection.entries else
        listOf(InspectionSection.LFO, InspectionSection.FUN, InspectionSection.FILTER)
    for (section in sections) {
        val fields = layer.fields.keys.filter { it.section == section }
        if (fields.isEmpty()) continue
        val title = if (!extended && section == InspectionSection.FILTER) "Candidato filtro" else section.title
        InspectionFieldGroup(title, layer, fields)
    }
    if (extended) InspectionExtendedEvidence(layer)
    EvidenceSection("Previsioni del compilatore") {
        val lfo = layer.lfo
        if (lfo.value != null) {
            Text("LFO1 · fase ${word(lfo.value.phase)} · word iniziale ${word(lfo.value.initial)}")
        } else {
            Text("LFO1 · UNKNOWN · ${lfo.reason}")
        }
        val funSelectors = layer.funSelectors
        if (funSelectors.value != null) {
            Text("FUN1 · selettore ${funSelectors.value.directory} · A ${word(funSelectors.value.inputA)} · B ${word(funSelectors.value.inputB)}")
        } else {
            Text("FUN1 · UNKNOWN · ${funSelectors.reason}")
        }
    }
    EvidenceSection("Istruzione statica") {
        val instruction = layer.instruction
        Text(instruction.value ?: "UNKNOWN · ${instruction.reason}")
        if (instruction.evidence.isNotEmpty()) {
            Text(instruction.evidence.joinToString(" · "), style = MaterialTheme.typography.bodySmall)
        }
    }
    Text("Osservazioni hardware: assenti nel formato del rapporto.",
        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
private fun InspectionFieldGroup(title: String, layer: InspectionLayer, fields: List<SoundInspectionField>) {
    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Text(title, style = MaterialTheme.typography.titleSmall)
        fields.forEach { field ->
            val raw = layer.fields.getValue(field)
            Text("${field.label} · ${rawDisplay(raw, field.width)}", style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.testTag("inspection-field-${field.id}"))
        }
    }
}

@Composable
private fun InspectionExtendedEvidence(layer: InspectionLayer) {
    var showDetails by remember(layer) { mutableStateOf(false) }
    Text("Semantica PC1X · UNKNOWN", style = MaterialTheme.typography.bodyMedium)
    val references = layer.details.flatMap { (field, details) ->
        details.references.map { field to it }
    }.groupBy { (_, reference) -> reference.type }
    for (type in InspectionReferenceClass.entries) {
        val entries = references[type] ?: continue
        EvidenceSection(type.label) {
            for ((field, reference) in entries) {
                Text("${field.label} · ${reference.source}", style = MaterialTheme.typography.bodyMedium)
                Text(reference.scope, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
    TextButton(onClick = { showDetails = !showDetails }, modifier = Modifier.testTag("inspection-field-details")) {
        Text(if (showDetails) "Nascondi origine e limiti" else "Mostra origine e limiti")
    }
    if (showDetails) {
        EvidenceSection("Origine e limiti dichiarati") {
            for ((field, details) in layer.details) {
                Text(field.label, style = MaterialTheme.typography.titleSmall)
                Text(details.origin, style = MaterialTheme.typography.bodySmall)
                Text("Interpretazione · ${details.interpretationReason}", style = MaterialTheme.typography.bodySmall)
                Text("Dominio di modifica · ${details.editingDomainReason}", style = MaterialTheme.typography.bodySmall)
                Text(details.evidenceNeeded, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
private fun EvidenceSection(title: String, content: @Composable () -> Unit) {
    Surface(Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium, color = MaterialTheme.colorScheme.surface) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(title, color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.titleSmall)
            content()
        }
    }
}

@Composable
private fun InspectionComparison(differences: List<InspectionDifference>, layer: Int,
    changedOnly: Boolean, setChangedOnly: (Boolean) -> Unit, extended: Boolean) {
    val counts = differences.groupingBy { it.status }.eachCount()
    val equalModulation = differences.count { it.field.isModulation && it.status == InspectionStatus.EQUAL }
    Text("Confronto raw del rapporto", style = MaterialTheme.typography.titleMedium)
    Text("Uguali: ${counts[InspectionStatus.EQUAL] ?: 0} · Differenze: ${counts[InspectionStatus.DIFFERENT] ?: 0} · Non confrontabili: ${counts[InspectionStatus.NOT_COMPARABLE] ?: 0}",
        style = MaterialTheme.typography.bodyMedium)
    Text("LFO1/FUN1 uguali (raw): $equalModulation", style = MaterialTheme.typography.bodySmall)
    if (extended) {
        Text("Equivalenza semantica · UNKNOWN", style = MaterialTheme.typography.bodySmall)
    }
    FilterChip(selected = changedOnly, onClick = { setChangedOnly(!changedOnly) },
        label = { Text("Solo differenze") }, modifier = Modifier.testTag("inspection-changed-only"))
    val rows = differences.filter { it.layer == layer && (!changedOnly || it.status == InspectionStatus.DIFFERENT) }
    if (rows.isEmpty()) Text("Nessuna differenza raw nel layer $layer.")
    rows.forEach { item ->
        HorizontalDivider()
        val status = when (item.status) {
            InspectionStatus.EQUAL -> "Uguale"
            InspectionStatus.DIFFERENT -> "Diverso"
            InspectionStatus.NOT_COMPARABLE -> "Non confrontabile"
        }
        val label = when {
            item.field == SoundInspectionField.FILTER_COARSE -> "Filter Coarse candidato"
            item.field.isModulation -> "${item.field.section.title} ${item.field.label}"
            else -> item.field.label
        }
        Text("$label · $status", style = MaterialTheme.typography.titleSmall,
            modifier = Modifier.testTag("inspection-diff-${item.field.id}"))
        Text("A ${rawDisplay(item.left, item.field.width)}  /  B ${rawDisplay(item.right, item.field.width)}",
            style = MaterialTheme.typography.bodyMedium)
        if (item.status != InspectionStatus.EQUAL) {
            Text(item.reason, style = MaterialTheme.typography.bodySmall)
            Text(item.evidenceNeeded, style = MaterialTheme.typography.bodySmall)
        }
    }
}

private fun word(value: Int): String = "0x" + value.toString(16).uppercase().padStart(4, '0')
private fun rawDisplay(raw: InspectionValue<Int>, width: Int): String =
    raw.value?.let { "0x" + it.toString(16).uppercase().padStart(width * 2, '0') } ?: "UNKNOWN · ${raw.reason}"
