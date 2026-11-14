package it.giuseppe.pc1xcontrol.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import it.giuseppe.pc1xcontrol.midi.PassiveMidiInventory
import org.junit.Rule
import org.junit.Test

class PassiveMidiInventoryPanelTest {
    @get:Rule val compose = createComposeRule()
    @Test fun showsPassiveAndEmptyState() {
        compose.setContent { PassiveMidiInventoryContent(PassiveMidiInventory.State()) {} }
        compose.onNodeWithText("PASSIVE MIDI INVENTORY").assertIsDisplayed()
        compose.onNodeWithText("No Android MIDI devices visible. Check the USB interface and Android availability.").assertIsDisplayed()
    }
}
