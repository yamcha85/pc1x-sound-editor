package it.giuseppe.pc1xcontrol.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import it.giuseppe.pc1xcontrol.pc1x.ResearchDiffModel
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ResearchDiffPanelTest {
    @get:Rule val compose = createComposeRule()
    private fun frame(change: Boolean): ByteArray {
        val header = byteArrayOf(0xf0.toByte(), 7, 0, 0x78, 9, 1, 10, 1, 2, 0, 4, 10, 0)
        val packed = ByteArray((522 * 8 + 6) / 7)
        if (change) packed[0] = 1
        return header + "Synthetic".toByteArray(Charsets.US_ASCII) + byteArrayOf(0, 1) + packed + byteArrayOf(if (change) 1 else 0, 0xf7.toByte())
    }
    @Test fun selectCompareAndClear() {
        val model = ResearchDiffModel()
        var state by mutableStateOf(model.state)
        compose.setContent { MaterialTheme {
            ResearchDiffPanel(state, false,
                onSelect = { side -> state = model.select(side, frame(side == ResearchDiffModel.Side.B)) },
                onCompare = { state = model.compare() }, onClear = { state = model.clear() })
        } }
        compose.onNodeWithText("CHOOSE A").performClick()
        compose.onNodeWithText("CHOOSE B").performClick()
        compose.onNodeWithText("COMPARE", substring = false).performClick()
        compose.onNodeWithText("raw differences", substring = true).assertIsDisplayed()
        compose.onNodeWithText("Body 0", substring = true).assertIsDisplayed()
        compose.onNodeWithText("CLEAR").performClick()
        compose.onNodeWithText("A: not selected").assertIsDisplayed()
    }
}
