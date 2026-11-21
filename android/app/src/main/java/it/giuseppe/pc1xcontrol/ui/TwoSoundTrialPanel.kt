package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.SoundTrialReadiness
import it.giuseppe.pc1xcontrol.pc1x.SoundTrialStage

@Composable
internal fun TwoSoundTrialPanel(
    original: SoundTrialReadiness,
    newSound: SoundTrialReadiness,
) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("TWO-SOUND TEST", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text("A/B preparation for the Kurzweil PC1X · no files to choose here")
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            TrialSoundCard(
                modifier = Modifier.weight(1f),
                title = "SOUND A · ORIGINAL",
                name = "Solar Lead · User 001",
                origin = "Original PC1X OS 1.01 Program backup",
                compatibility = "PC1X OS 1.01: not verified for a local payload",
                readiness = original,
                actionLabel = "TRY SOUND A",
                testTag = "trial-sound-a",
            )
            TrialSoundCard(
                modifier = Modifier.weight(1f),
                title = "SOUND B · NEW DESIGN",
                name = "Aurora Lead",
                origin = "Sound-design brief only · no Program payload",
                compatibility = "PC1X OS 1.01: not verified",
                readiness = newSound,
                actionLabel = "TRY SOUND B",
                testTag = "trial-sound-b",
            )
        }
        Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("WHY THE TEST IS DISABLED", fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                Text("The original backup is not available in this checkout, and a hash cannot recreate its bytes. Aurora Lead is a creative specification, not a PC1X Program.")
                Text("PC1X-044 preflight: no serializer, 0/56 generally writable fields, no confirmed destination slot. No sound or data will be sent from this page.")
                Text("When the original backup is available, the next step is to verify its exact frame, Program identity, OS 1.01 context, and readback before planning any test.", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
private fun TrialSoundCard(
    modifier: Modifier,
    title: String,
    name: String,
    origin: String,
    compatibility: String,
    readiness: SoundTrialReadiness,
    actionLabel: String,
    testTag: String,
) {
    Card(modifier.testTag(testTag), shape = RoundedCornerShape(18.dp)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
            Text(title, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
            Text(name, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            Text(origin)
            Text(compatibility, style = MaterialTheme.typography.bodySmall)
            Text("STATUS · ${readiness.stage.displayName()}", fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.error)
            Text(readiness.reason, style = MaterialTheme.typography.bodySmall)
            Button(onClick = {}, enabled = false, modifier = Modifier.fillMaxWidth().testTag("disabled-$testTag")) {
                Text(actionLabel)
            }
        }
    }
}

private fun SoundTrialStage.displayName(): String = when (this) {
    SoundTrialStage.NOT_READY -> "NOT READY"
    SoundTrialStage.READY_FOR_REVIEW -> "READY FOR REVIEW"
    SoundTrialStage.AWAITING_USER_CONFIRMATION -> "AWAITING YOUR CONFIRMATION"
    SoundTrialStage.VERIFIED -> "VERIFIED"
    SoundTrialStage.BLOCKED -> "BLOCKED"
}
