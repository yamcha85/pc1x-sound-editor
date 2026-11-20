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
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramImport
import androidx.compose.material3.Text
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class ResearchLayerViewTest {
    @get:Rule val compose = createComposeRule()

    @Test fun invalidFrameIsRenderedAsErrorWithoutPartialProgram() {
        val state = ResearchProgramImport.parse(byteArrayOf(1, 2, 3))
        assertTrue(state is ResearchProgramImport.Result.Error)
        compose.setContent { MaterialTheme { when (state) {
            is ResearchProgramImport.Result.Success -> ResearchLayerView(state.program)
            is ResearchProgramImport.Result.Error -> Text(state.message)
        } } }
        compose.onNodeWithText("Unsupported or invalid Program frame", substring = true).assertIsDisplayed()
        compose.onNodeWithText("LAYER 1", substring = true).assertDoesNotExist()
    }

    @Test fun syntheticFrameFlowsThroughImporterCodecStateAndUi() {
        val body = ByteArray(522); body[290 + 183] = 2
        val packed = mutableListOf<Byte>(); var accumulator = 0; var bits = 0
        for (b in body) {
            accumulator = (accumulator shl 8) or (b.toInt() and 255); bits += 8
            while (bits >= 7) { bits -= 7; packed.add(((accumulator shr bits) and 127).toByte()); accumulator = accumulator and ((1 shl bits) - 1) }
        }
        if (bits > 0) packed.add(((accumulator shl (7 - bits)) and 127).toByte())
        val prefix = byteArrayOf(0xf0.toByte(), 7, 0, 0x78, 9, 1, 10, 1, 2, 0, 4, 10, 0) + "Synthetic".toByteArray() + byteArrayOf(0, 1)
        val checksum = (packed.sumOf { it.toInt() and 255 } and 127).toByte()
        val input = prefix + packed.toByteArray() + byteArrayOf(checksum, 0xf7.toByte())
        val state = ResearchProgramImport.parse(input)
        assertTrue(state is ResearchProgramImport.Result.Success)
        compose.setContent { MaterialTheme { when (state) {
            is ResearchProgramImport.Result.Success -> ResearchLayerView(state.program)
            is ResearchProgramImport.Result.Error -> Text(state.message)
        } } }
        compose.onNodeWithText("DSP1  473 / +183   02", substring = true).assertIsDisplayed()
        val corrupt = input.copyOf(); corrupt[corrupt.lastIndex - 1] = (checksum.toInt() xor 1).toByte()
        assertTrue(ResearchProgramImport.parse(corrupt) is ResearchProgramImport.Result.Error)
    }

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
