package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Column
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SoundDesignBriefPanelTest {
    @get:Rule val compose = createComposeRule()
    @Test fun arbitrarySoundCreatesResearchOnlyBrief() {
        compose.setContent { Column(Modifier.verticalScroll(rememberScrollState())) { SoundDesignBriefPanel() } }
        compose.onNodeWithText("Desired sound (required)").performTextInput("A warm evolving pad")
        compose.onNodeWithText("Artist (optional)").performScrollTo().performTextInput("Any artist")
        compose.onNodeWithText("Attack", substring = false).performScrollTo().performTextInput("slow")
        compose.onNodeWithText("CREATE BRIEF", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("IN-MEMORY BRIEF · RESEARCH ONLY").performScrollTo().assertIsDisplayed()
    }
}
