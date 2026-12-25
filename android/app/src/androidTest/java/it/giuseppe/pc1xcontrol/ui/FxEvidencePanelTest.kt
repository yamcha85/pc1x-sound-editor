package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxField
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxInspector
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxRawByte
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxReport
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class FxEvidencePanelTest {
    @get:Rule val compose = createComposeRule()

    @Test fun presentsDeclaredReferencesWithoutAuthenticatingTheCurrentFrame() {
        val report = ExperimentalFxReport(
            fields = listOf(
                ExperimentalFxField(
                    id = ExperimentalFxInspector.FXA_CHORUS_ID,
                    title = "FX-A Mix Chorus raw byte candidate",
                    offset = 56,
                    width = 1,
                    raw = 50,
                    referenceLabel = "50%",
                    referenceContext = "Solar Lead · User 001 · FX-A 200 Basic Chorus Delay · OS reported 1.01",
                    provenance = "PC1X-157 declared panel series, 9 November 2026",
                    dependency = null,
                    contextNote = null,
                ),
                ExperimentalFxField(
                    id = ExperimentalFxInspector.FXB_REVERB_TIME_ID,
                    title = "FX-B Reverb Time raw byte candidate",
                    offset = 60,
                    width = 1,
                    raw = 15,
                    referenceLabel = null,
                    referenceContext = "Solar Lead · User 001 · FX-B 18 Sax Chamber · OS reported 1.01",
                    provenance = "PC1X-159 declared panel series, 9 November 2026",
                    dependency = null,
                    contextNote = null,
                ),
                ExperimentalFxField(
                    id = "fxa-context-mismatch",
                    title = "FX-A Mix Chorus raw byte candidate",
                    offset = 56,
                    width = 1,
                    raw = 50,
                    referenceLabel = null,
                    referenceContext = "Solar Lead · User 001 · FX-A 200 Basic Chorus Delay · OS reported 1.01",
                    provenance = "PC1X-157 declared panel series, 9 November 2026",
                    dependency = "The selector and mix also co-varied in the declared series.",
                    contextNote = "UNKNOWN — declared context requires raw FX-A selector 200; this frame's raw candidate word is 102.",
                ),
            ),
            additionalRawBytes = listOf(ExperimentalFxRawByte(offset = 49, raw = 18)),
        )
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    FxEvidencePanel(report)
                }
            }
        }

        compose.onNodeWithTag("fx-evidence-title").assertIsDisplayed()
        compose.onNodeWithText("Raw: 50 (0x32)").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Catalog point match · reference only: 50%").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("PC1X-157 declared panel series, 9 November 2026").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("UNKNOWN — declared context requires raw FX-A selector 200; this frame's raw candidate word is 102.")
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Dependency / limit: The selector and mix also co-varied in the declared series.")
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("UNKNOWN — no declared point matches this raw value.").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("not a verified value for this frame", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Program, User 001 slot, installed OS, restore state and provenance are not authenticated", substring = true)
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Reverb Time context gating uses body+49 only as a raw candidate", substring = true)
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("fx-evidence-raw-only").performScrollTo().assertIsDisplayed()
    }
}
