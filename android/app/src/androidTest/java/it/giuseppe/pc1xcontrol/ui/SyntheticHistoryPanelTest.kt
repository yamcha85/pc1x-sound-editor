package it.giuseppe.pc1xcontrol.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import org.junit.Rule
import org.junit.Test

class SyntheticHistoryPanelTest {
    @get:Rule val compose = createComposeRule()
    @Test fun openAndChangeSyntheticValue() {
        compose.setContent { SyntheticHistoryPanel() }
        compose.onNodeWithText("OPEN SIMULATION").performClick()
        compose.onNodeWithText("CHANGE SLOT 1").performClick()
        compose.onNodeWithText("Synthetic slots: 1 / 0 / 0 / 0").assertIsDisplayed()
    }
}
