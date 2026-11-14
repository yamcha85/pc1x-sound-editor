package it.pc1x.offline

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.test.hasText
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class OfflineViewerTest {
    @get:Rule val compose = createComposeRule()

    @Test fun selectsProgramsLayersAndDisplaysRawEvidence() {
        compose.setContent { MaterialTheme { OfflineViewer() } }
        compose.onNodeWithText("Synthetic 1 layer", substring = true).assertIsDisplayed()
        compose.onNodeWithText("Synthetic 4 layers", substring = true).performClick()
        compose.onNodeWithText("4", substring = false).performClick()
        compose.onNodeWithText("Layer 4", substring = false).assertIsDisplayed()
        compose.onNodeWithText("Raw 7F", substring = true).assertIsDisplayed()
        compose.onNodeWithText("PC1X_ALIGNMENT_CANDIDATE", substring = true).assertExists()
    }

    @Test fun emptyAndLongTextCanBeReached() {
        compose.setContent { MaterialTheme { OfflineViewer(ViewerState()) } }
        compose.onNodeWithText("No programs available").assertIsDisplayed()
        compose.onNodeWithText("No layer selected").assertIsDisplayed()
    }

    @Test fun decodeErrorIsVisible() {
        val state = SyntheticRepository().decode(listOf(byteArrayOf(1)))
        compose.setContent { MaterialTheme { OfflineViewer(state) } }
        compose.onNodeWithText("Synthetic data could not be decoded", substring = true).assertIsDisplayed()
    }

    @Test fun detailsScrollToLongText() {
        val longName = "Long parameter label " + "for accessibility ".repeat(8)
        val fields = (0..20).map { Field(if (it == 20) longName else "Field $it", it, it, "CANDIDATE", null) }
        val programs = listOf(Program("Long example", listOf(Layer(1, fields))))
        compose.setContent { MaterialTheme { OfflineViewer(ViewerState(programs)) } }
        compose.onNodeWithTag("fields").performScrollToNode(hasText(longName))
        compose.onNodeWithText(longName).assertIsDisplayed()
    }
}
