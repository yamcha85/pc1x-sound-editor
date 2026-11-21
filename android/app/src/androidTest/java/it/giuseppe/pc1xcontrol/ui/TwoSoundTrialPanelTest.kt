package it.giuseppe.pc1xcontrol.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithTag
import org.junit.Rule
import org.junit.Test
import it.giuseppe.pc1xcontrol.pc1x.CurrentPc1xSoundTrials

class TwoSoundTrialPanelTest {
    @get:Rule val compose = createComposeRule()

    @Test fun bothTrialsAreDistinctAndBlockedWithoutOpeningFilePicker() {
        compose.setContent {
            MaterialTheme {
                TwoSoundTrialPanel(CurrentPc1xSoundTrials.original, CurrentPc1xSoundTrials.newSound)
            }
        }
        compose.onNodeWithText("SOUND A · ORIGINAL").assertIsDisplayed()
        compose.onNodeWithText("Solar Lead · User 001").assertIsDisplayed()
        compose.onNodeWithText("SOUND B · NEW DESIGN").assertIsDisplayed()
        compose.onNodeWithText("Aurora Lead").assertIsDisplayed()
        compose.onNodeWithText("no files to choose here", substring = true).assertIsDisplayed()
        compose.onNodeWithText("WHY THE TEST IS DISABLED").assertIsDisplayed()
        compose.onNodeWithTag("disabled-trial-sound-a").assertIsNotEnabled()
        compose.onNodeWithTag("disabled-trial-sound-b").assertIsNotEnabled()
    }
}
