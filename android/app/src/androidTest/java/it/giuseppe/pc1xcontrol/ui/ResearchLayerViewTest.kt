package it.giuseppe.pc1xcontrol.ui

import android.graphics.Bitmap
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.captureToImage
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramCodec
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class ResearchLayerViewTest {
    @get:Rule val compose = createComposeRule()

    @Test fun singleLayerShowsRawCandidateWithoutOtherLayers() {
        val body = ByteArray(522); body[290 + 183] = 2
        val decoded = ResearchProgramCodec.body(body).copy(name = "Synthetic")
        compose.setContent { MaterialTheme { ResearchLayerView(decoded) } }
        compose.onNodeWithText("LAYER 1", substring = true).assertIsDisplayed()
        compose.onNodeWithText("DSP1  473 / +183   02", substring = true).assertIsDisplayed()
        compose.onNodeWithText("L2", substring = true).assertDoesNotExist()
    }

    @Test fun layerSelectionAndRawEvidenceAreVisible() {
        val body = ByteArray(1218)
        for (i in 0..3) {
            val base = 290 + i * 232
            body[base + 183] = (2 + i).toByte()
            body[base + 199] = 0x7f
            body[base + 226] = i.toByte()
            body[base + 227] = 0xfe.toByte()
        }
        val decoded = ResearchProgramCodec.body(body).copy(name = "Synthetic", checksumValidated = true)
        compose.setContent { MaterialTheme { ResearchLayerView(decoded) } }
        compose.onNodeWithText("LAYER 1", substring = true).assertIsDisplayed()
        compose.onNodeWithText("DSP1  473 / +183   02", substring = true).assertIsDisplayed()
        compose.onNodeWithText("L4", substring = true).performClick()
        compose.onNodeWithText("LAYER 4", substring = true).assertIsDisplayed()
        compose.onNodeWithText("DSP1  1169 / +183   05", substring = true).assertIsDisplayed()
        compose.onNodeWithText("bit 0x04 remains unknown", substring = true).assertIsDisplayed()
        val bitmap = compose.onRoot().captureToImage().asAndroidBitmap()
        val dir = InstrumentationRegistry.getInstrumentation().targetContext.getExternalFilesDir(null)!!
        File(dir, "research-layer-ui-test.png").outputStream().use { bitmap.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }
}
