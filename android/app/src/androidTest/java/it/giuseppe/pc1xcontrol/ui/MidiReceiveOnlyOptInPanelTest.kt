package it.giuseppe.pc1xcontrol.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class MidiReceiveOnlyOptInPanelTest {
    @get:Rule val compose = createComposeRule()

    @Test fun coldStartNeverConnectsUntilButtonAndNeverSends() {
        var opens = 0
        var disconnects = 0
        val gate = MidiStartupGate(object : MidiStartupGate.Transport {
            override fun connectReceiveOnly() { opens++ }
            override fun disconnect() { disconnects++ }
        })
        var visible by mutableStateOf(gate.state.value)
        compose.setContent { MaterialTheme {
            MidiReceiveOnlyOptInPanel(visible, false,
                onConnect = { gate.requestReceiveOnly(); visible = gate.state.value },
                onDisconnect = { gate.disconnect(); visible = gate.state.value })
        } }
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").assertIsNotEnabled()
        assertEquals(0, opens)
        compose.runOnIdle { gate.onForeground(); visible = gate.state.value }
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").performClick()
        assertEquals(1, opens)
        compose.onNodeWithText("DISCONNECT MIDI").assertIsDisplayed()
        compose.onNodeWithText("DISCONNECT MIDI").performClick()
        assertEquals(1, disconnects)
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").assertIsDisplayed()
    }
}
