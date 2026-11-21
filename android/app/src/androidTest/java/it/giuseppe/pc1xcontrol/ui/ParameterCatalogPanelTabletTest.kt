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
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ParameterCatalogPanelTabletTest {
    @get:Rule val compose = createComposeRule()
    @Test fun catalogAndInvalidProposalAreReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("All 56 candidate fields are read-only", substring = true).assertExists()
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
        compose.onNodeWithText("Editing unavailable / missing proof", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Layer 2").performScrollTo().performClick()
        compose.onNodeWithText("684, 685", substring = true).performScrollTo().assertIsDisplayed()
    }
}
