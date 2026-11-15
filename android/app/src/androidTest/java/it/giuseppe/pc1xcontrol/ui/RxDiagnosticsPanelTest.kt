package it.giuseppe.pc1xcontrol.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticView
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticsCounter
import org.junit.Rule
import org.junit.Test

class RxDiagnosticsPanelTest {
    @get:Rule val compose = createComposeRule()
    @Test fun permissionAndCountsAreVisible() {
        compose.setContent { RxDiagnosticsPanel(RxDiagnosticView(RxDiagnosticView.Phase.PERMISSION, "Synthetic MIDI", "Android MIDI", 0), RxDiagnosticsCounter.Counts(total = 2)) {} }
        compose.onNodeWithText("Waiting for Android USB permission").assertIsDisplayed()
        compose.onNodeWithText("Complete messages since reset (maximum 1,000,000 per count): 2").assertIsDisplayed()
        compose.onNodeWithText("RESET DIAGNOSTICS").assertIsDisplayed()
    }
}
