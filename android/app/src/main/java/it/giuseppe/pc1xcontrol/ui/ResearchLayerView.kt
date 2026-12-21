package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramCodec
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxReport

/** Read-only view of candidate bytes; selecting a layer never touches the instrument. */
@Composable
internal fun ResearchLayerView(
    decoded: ResearchProgramCodec.Decoded,
    fxEvidence: ExperimentalFxReport? = null,
    fxEvidenceUnavailable: String? = null,
) {
    var selected by remember(decoded) { mutableIntStateOf(0) }
    Surface(Modifier.fillMaxWidth(), color = Color(0xFF202A36), contentColor = Color(0xFFF2F6FA)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("RESEARCH LAYERS · ${decoded.name ?: "unnamed"}", style = MaterialTheme.typography.titleMedium)
            Text((if (decoded.checksumValidated) "Observed checksum matches. " else "No frame checksum verified. ") + "Offsets are candidates; PC1X behavior and OS 2.02 are unverified.", style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                decoded.layers.forEachIndexed { index, layer ->
                    TextButton(onClick = { selected = index }, colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFF9BD9FF))) {
                        Text(if (index == selected) "L${layer.number} ●" else "L${layer.number}")
                    }
                }
            }
            decoded.layers.getOrNull(selected)?.let { layer ->
                Text("LAYER ${layer.number} · BODY / LAYER OFFSET · RAW", style = MaterialTheme.typography.labelMedium)
                layer.fields.forEach { field ->
                    val label = when (field.relativeOffset) {
                        183 -> "DSP1"
                        199 -> "DSP2"
                        226 -> "Amp Pad"
                        227 -> "Shared"
                        else -> "Unknown"
                    }
                    Text("$label  ${field.absoluteOffset} / +${field.relativeOffset}   %02X   CANDIDATE".format(field.value), fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodyMedium)
                }
                Text("+227 is shared; bit 0x04 remains unknown.", style = MaterialTheme.typography.bodySmall)
            }
            fxEvidence?.let { FxEvidencePanel(it) }
            fxEvidenceUnavailable?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
}
