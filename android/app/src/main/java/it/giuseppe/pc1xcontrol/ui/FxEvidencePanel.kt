package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.testTag
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxField
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxReport

@Composable
internal fun FxEvidencePanel(report: ExperimentalFxReport, modifier: Modifier = Modifier) {
    Column(
        modifier = modifier.fillMaxWidth().padding(10.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(
            "FX REFERENCE POINTS · READ ONLY",
            style = MaterialTheme.typography.titleSmall,
            modifier = Modifier.testTag("fx-evidence-title"),
        )
        Text(
            "A match is only a comparison with a declared catalog point, not a verified value for this frame.",
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            "The frame's Program, User 001 slot, installed OS, restore state and provenance are not authenticated. " +
                "A match does not prove the current sound, a general value range, or writability.",
            style = MaterialTheme.typography.bodySmall,
        )
        Text(
            "Reverb Time context gating uses body+49 only as a raw candidate; this view does not verify that byte's meaning.",
            style = MaterialTheme.typography.bodySmall,
        )
        report.fields.forEach { field -> FxEvidenceFieldView(field) }
        Text(
            "Additional body bytes · raw only; parameter identity and meaning UNKNOWN",
            style = MaterialTheme.typography.labelMedium,
        )
        Text(
            report.additionalRawBytes.joinToString("  ") { value ->
                "body+${value.offset}=${formatRaw(value.raw, 1)} (UNKNOWN)"
            },
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.testTag("fx-evidence-raw-only"),
        )
    }
}

@Composable
private fun FxEvidenceFieldView(field: ExperimentalFxField) {
    Column(
        modifier = Modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(2.dp),
    ) {
        Text(
            "${field.title} · body+${field.offset}, ${field.width} byte(s)",
            style = MaterialTheme.typography.labelLarge,
        )
        Text("Raw: ${formatRaw(field.raw, field.width)}", style = MaterialTheme.typography.bodySmall)
        val comparison = field.contextNote
            ?: field.referenceLabel?.let { "Catalog point match · reference only: $it" }
            ?: field.firmwareReference?.let { "Firmware OS 1.01 · reference only: $it (C-PC1X-109)" }
            ?: "UNKNOWN — no declared point matches this raw value."
        Text(
            comparison,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.testTag("fx-evidence-${field.id}-comparison"),
        )
        Text("Declared context: ${field.referenceContext}", style = MaterialTheme.typography.bodySmall)
        Text("Provenance: ${field.provenance}", style = MaterialTheme.typography.bodySmall)
        field.dependency?.let {
            Text("Dependency / limit: $it", style = MaterialTheme.typography.bodySmall)
        }
    }
}

private fun formatRaw(raw: Int, width: Int): String =
    "$raw (0x${raw.toString(16).uppercase().padStart(width * 2, '0')})"
