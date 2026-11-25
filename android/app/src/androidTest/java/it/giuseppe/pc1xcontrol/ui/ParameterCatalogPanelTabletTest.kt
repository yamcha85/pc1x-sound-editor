package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.Column
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ParameterCatalogPanelTabletTest {
    @get:Rule val compose = createComposeRule()
    @Test fun catalogAndInvalidProposalAreReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE", substring = true).assertExists()
        compose.onNodeWithText("External JSON proposal").performClick()
        compose.onNodeWithText("Paste proposal JSON").performScrollTo().performTextInput("not json")
        compose.onNodeWithText("Preview", useUnmergedTree = true).performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Invalid JSON", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Clear").performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).assertDoesNotExist()
    }
    @Test fun emptySearchAndLongDocumentationRemainReachable() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("Search ID, name or category").performScrollTo().performTextInput("no-such-pc1x-candidate")
        compose.onNodeWithText("0 fields · page 1/1").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("DOCUMENTED CONTROLS", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("No fallback to User or other banks", substring = true).performScrollTo().assertIsDisplayed()
    }
    @Test fun searchAndLayerDetailsAreReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("Search ID, name or category").performScrollTo().performTextInput("keymap_id_candidate")
        compose.onNodeWithText("1 fields · page 1/1").performScrollTo().assertIsDisplayed()
        compose.onAllNodesWithText("keymap_id_candidate", substring = true)
            .get(1) // The first match is the search field's entered text; the second is the result card.
            .performScrollTo()
            .performClick()
        compose.onNodeWithText("Editing unavailable:", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("catalog-layer-2").performScrollTo().performClick()
        compose.onAllNodesWithText("keymap_id_candidate", substring = true).get(1).performScrollTo().performClick()
        compose.onNodeWithText("684, 685", substring = true).performScrollTo().assertIsDisplayed()
    }

    @Test fun syntheticGraphIsInspectableAndCatalogRemainsReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("VIEW RESEARCH GRAPH").performScrollTo().performClick()
        compose.onNodeWithText("Synthetic relationships only", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("synthetic.layer.algorithm").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Algorithm scope and selector domain are unverified on PC1X.", substring = true)
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("HIDE RESEARCH GRAPH").performScrollTo().performClick()
        compose.onNodeWithText("synthetic.layer.algorithm").assertDoesNotExist()
        compose.onNodeWithText("READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE", substring = true)
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("catalog-layer-2").performScrollTo().performClick()
        compose.onNodeWithText("LAYER 2", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("ALGORITHM UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
    }

    @Test fun evidenceOsAndAccessFiltersKeepEveryFieldReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("PROGRAM IDENTITY UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("OS: All", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("PC1X OS 2.02 untested", substring = false).performClick()
        compose.onNodeWithText("56 fields · page 1/10", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Evidence: All", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("PC2 editor", substring = false).performClick()
        compose.onNodeWithText("Evidence tags describe source material", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Access: read-only", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("Writable only", substring = false).performClick()
        compose.onNodeWithText("0 fields · page 1/1", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Access: writable", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("Read-only only", substring = false).performClick()
        compose.onNodeWithText("56 fields · page 1/10", substring = false).performScrollTo().assertIsDisplayed()
    }

    @Test fun syntheticExternalJsonShowsBlockedPreview() {
        val proposal = InstrumentationRegistry.getInstrumentation().context.assets
            .open("external-patch-synthetic.json").bufferedReader().use { it.readText() }
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("External JSON proposal").performClick()
        compose.onNodeWithText("Paste proposal JSON").performScrollTo().performTextInput(proposal)
        compose.onNodeWithText("Preview", useUnmergedTree = true).performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Current value and range UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("not authorized", substring = true).performScrollTo().assertIsDisplayed()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        // Dismiss the on-screen keyboard so the screenshot captures the preview findings.
        ParcelFileDescriptor.AutoCloseInputStream(
            instrumentation.uiAutomation.executeShellCommand("input keyevent 4")
        ).close()
        SystemClock.sleep(500)
        val screenshotName = "tablet-json-preview-landscape.png"
        ParcelFileDescriptor.AutoCloseInputStream(
            instrumentation.uiAutomation.executeShellCommand("screencap -p /data/local/tmp/$screenshotName")
        ).close()
    }
}
