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
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionField
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionReport
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionState
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SoundInspectionPanelTest {
    @get:Rule val compose = createComposeRule()

    private fun os101Report(): SoundInspectionReport {
        val bytes = InstrumentationRegistry.getInstrumentation().context.assets
            .open("sound-inspection-v2-synthetic.json").use(SoundInspectionDecoder::readBounded)
        val json = JSONObject(bytes.decodeToString()).put("comparison", JSONObject.NULL)
        val program = json.getJSONObject("program").put("program", "OS 1.01 Synthetic")
        program.put("os", "1.01").put("format", "pinned_pc1_os101_primary_compact")
            .put("input_sha256", "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630")
        val layers = program.getJSONArray("layers")
        for (layerIndex in 0 until layers.length()) {
            val layer = layers.getJSONObject(layerIndex)
            val fields = layer.getJSONObject("fields")
            for (id in fields.keys()) {
                val field = fields.getJSONObject(id)
                field.getJSONObject("context").put("os", "1.01")
                    .put("format", "pinned_pc1_os101_primary_compact")
                val reference = JSONObject().put("class", "raw").put("source", "Synthetic OS 1.01 raw")
                    .put("scope", "Synthetic raw-only scope")
                field.put("references", JSONArray().put(reference))
            }
            val predictions = layer.getJSONObject("predictions")
            predictions.getJSONObject("lfo1_compiler_initial").put("reason", "OS 1.01 synthetic unknown")
            predictions.getJSONObject("fun1_compiler_selectors").put("reason", "OS 1.01 synthetic unknown")
            layer.getJSONObject("observations").getJSONObject("fun1_target_instruction")
                .put("reason", "OS 1.01 synthetic unknown")
        }
        return SoundInspectionDecoder.decode(json.toString().encodeToByteArray())
    }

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
        compose.onNodeWithText("Formato dichiarato: Form 1 espanso").assertIsDisplayed()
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
        compose.onNodeWithText("Formato dichiarato: Primary compatto OS 2.02").performScrollTo().assertIsDisplayed()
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

    @Test fun factoryOs101ShowsDistinctHeaderEighteenRawFieldsAndUnknownEvidence() {
        val report = os101Report()
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    SoundInspectionPanel(SoundInspectionState(report), false, {}, {})
                }
            }
        }
        compose.onNodeWithText("OS 1.01 Synthetic").assertIsDisplayed()
        compose.onNodeWithText("Kurzweil PC1X · OS 1.01").assertIsDisplayed()
        compose.onNodeWithText("Formato dichiarato: Primary compatto OS 1.01").assertIsDisplayed()
        compose.onNodeWithText("Fonte dichiarata: Synthetic v2 fixture").assertIsDisplayed()
        compose.onNodeWithText("Rapporto v2 · 18 campi per layer").performScrollTo().assertIsDisplayed()
        for (field in SoundInspectionField.entries) {
            compose.onNodeWithTag("inspection-field-${field.id}").performScrollTo().assertIsDisplayed()
        }
        compose.onNodeWithText("Riferimenti sui dati raw").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Riferimenti modellati").assertDoesNotExist()
        compose.onNodeWithText("Riferimenti PC2").assertDoesNotExist()
        compose.onNodeWithText("Semantica PC1X · UNKNOWN").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("LFO1 · UNKNOWN · OS 1.01 synthetic unknown").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("FUN1 · UNKNOWN · OS 1.01 synthetic unknown").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("UNKNOWN · OS 1.01 synthetic unknown").performScrollTo().assertIsDisplayed()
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
