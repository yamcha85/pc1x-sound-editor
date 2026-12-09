package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import it.giuseppe.pc1xcontrol.MainActivity
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionDecoder
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionState
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SoundInspectionPanelTest {
    @get:Rule val compose = createComposeRule()

    @Test fun switchProgramAndLayerFilterDifferencesAndLeavePanel() {
        val bytes = InstrumentationRegistry.getInstrumentation().context.assets
            .open("sound-inspection-synthetic.json").use(SoundInspectionDecoder::readBounded)
        val report = SoundInspectionDecoder.decode(bytes)
        var backed = false
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    SoundInspectionPanel(SoundInspectionState(report), false, {}, { backed = true })
                }
            }
        }
        compose.onNodeWithText("Demo A", substring = false).assertIsDisplayed()
        for (side in listOf("b" to "Demo B", "a" to "Demo A")) {
            compose.onNodeWithTag("inspection-program-${side.first}").performScrollTo().performClick()
            compose.onNodeWithText(side.second, substring = false).performScrollTo().assertIsDisplayed()
            for (layer in 1..4) {
                compose.onNodeWithTag("inspection-layer-$layer").performScrollTo().performClick()
                compose.onNodeWithText("Phase · 0x0$layer").performScrollTo().assertIsDisplayed()
            }
        }
        compose.onNodeWithText("Previsioni del compilatore").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Istruzione statica").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-comparison").performScrollTo().performClick()
        compose.onNodeWithTag("inspection-layer-1").performScrollTo().performClick()
        compose.onNodeWithText("LFO1/FUN1 uguali (raw): 20").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-changed-only").performScrollTo().performClick()
        compose.onNodeWithTag("inspection-diff-filter_coarse_candidate_unverified").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-diff-lfo1_phase_candidate").assertDoesNotExist()
        compose.onNodeWithText("Parametri").performScrollTo().performClick()
        compose.runOnIdle { assertTrue(backed) }
    }

    @Test fun extendedReportShowsRawWordsAndSeparatedReferences() {
        val bytes = InstrumentationRegistry.getInstrumentation().context.assets
            .open("sound-inspection-v2-synthetic.json").use(SoundInspectionDecoder::readBounded)
        val report = SoundInspectionDecoder.decode(bytes)
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    SoundInspectionPanel(SoundInspectionState(report), false, {}, {})
                }
            }
        }
        compose.onNodeWithText("Rapporto v2 · 18 campi per layer").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Keymap A candidata · 0x12AB").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Keymap B candidata · 0xFFFF").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Selettore algoritmo DSP · 0x07").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Candidati filtro").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Riferimenti modellati").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Riferimenti PC2").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-field-details").performScrollTo().performClick()
        compose.onNodeWithText("Origine e limiti dichiarati").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-layer-2").performScrollTo().performClick()
        compose.onNodeWithText("Valori raw del layer 2").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-program-b").performScrollTo().performClick()
        compose.onNodeWithText("Keymap A candidata · 0xFFEE").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-comparison").performScrollTo().performClick()
        compose.onNodeWithTag("inspection-changed-only").performScrollTo().performClick()
        compose.onNodeWithText("Keymap A candidata · Diverso").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("A 0x12AB  /  B 0xFFEE").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Equivalenza semantica · UNKNOWN").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("inspection-diff-stereo_keymap_selector_b_candidate").assertDoesNotExist()
    }
}

@RunWith(AndroidJUnit4::class)
class SoundInspectionNavigationTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun inspectorIsReachableAndSystemBackReturnsToParameters() {
        compose.onNodeWithText("ADVANCED", substring = false).performClick()
        compose.onNodeWithText("PARAMS", substring = false).performClick()
        compose.onNodeWithText("ISPEZIONE TIMBRO", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("Apri rapporto JSON").performScrollTo().assertIsDisplayed()
        compose.runOnIdle { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.onNodeWithText("ISPEZIONE TIMBRO", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("SYSEX", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("COMPARE LOCAL PROGRAMS · READ ONLY").performScrollTo().assertIsDisplayed()
    }
}
