package it.giuseppe.pc1xcontrol.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.test.ext.junit.runners.AndroidJUnit4
import it.giuseppe.pc1xcontrol.pc1x.OfflineEditSession
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class OfflineEditPreviewTest {
    @get:Rule val compose = createComposeRule()

    @Test fun showsPreviewAndDisablesUnavailableActions() {
        val size = 522
        val header = byteArrayOf(0xf0.toByte(), 7, 0, 0x78, 9, 1, 10, 1, 2, 0, 4, 10, 0)
        val frame = header + "Synthetic".toByteArray(Charsets.US_ASCII) + byteArrayOf(0, 1) + ByteArray((size * 8 + 6) / 7) + byteArrayOf(0, 0xf7.toByte())
        val session = OfflineEditSession.open(frame)
        compose.setContent { MaterialTheme { OfflineEditPreview(session) } }
        compose.onNodeWithText("OFFLINE EXPERIMENT", substring = true).assertIsDisplayed()
        compose.onNodeWithText("Original / draft: identical", substring = true).assertIsDisplayed()
        compose.onNodeWithText("observed checksum matches", substring = true).assertIsDisplayed()
        compose.onNodeWithText("UNDO").assertIsNotEnabled()
        compose.onNodeWithText("RESET").assertIsNotEnabled()
    }
}
