package it.giuseppe.pc1xcontrol.ui

import android.graphics.Bitmap
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.captureToImage
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramCodec
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramImport
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxInspector
import androidx.compose.material3.Text
import org.junit.Assert.assertTrue
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertNull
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

    @Test fun importedProgramShowsFxReferencesForSupportedOriginalFrame() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val catalog = context.assets.open("pc1x-program-common-fx-observed.json")
            .bufferedReader(Charsets.UTF_8).use { it.readText() }
        val source = syntheticFxFrame()
        val sourceBefore = source.copyOf()
        val imported = ResearchProgramImport.parse(source) as ResearchProgramImport.Result.Success
        val originalCopy = imported.session.originalBytesForLocalBackup()
        val fxEvidence = requireNotNull(ExperimentalFxInspector.inspect(originalCopy, catalog))
        assertArrayEquals(sourceBefore, source)
        assertNull(ExperimentalFxInspector.inspect(syntheticImportedFrame(ByteArray(522), "Synthetic"), catalog))

        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    ResearchLayerView(imported.program, fxEvidence = fxEvidence)
                }
            }
        }
        compose.onNodeWithText("FX REFERENCE POINTS · READ ONLY").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Catalog point match · reference only: 50%").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Program, User 001 slot, installed OS, restore state and provenance are not authenticated", substring = true)
            .performScrollTo().assertIsDisplayed()
    }

    @Test fun unsupportedImportedProgramDoesNotShowFxReferences() {
        val unsupported = ResearchProgramImport.parse(syntheticImportedFrame(ByteArray(522), "Synthetic"))
            as ResearchProgramImport.Result.Success
        val unsupportedFrameMessage =
            "FX reference comparison unavailable for this imported frame; no labels are applied and the FX fields remain UNKNOWN."
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    ResearchLayerView(unsupported.program, fxEvidenceUnavailable = unsupportedFrameMessage)
                }
            }
        }
        compose.onNodeWithText(unsupportedFrameMessage).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("FX REFERENCE POINTS · READ ONLY").assertDoesNotExist()
    }

    private fun syntheticFxFrame(): ByteArray {
        val body = ByteArray(1218)
        val packedPrefix = intArrayOf(0x04, 0x01, 0x20, 0x40, 0x11, 0x5C, 0x62)
        var accumulator = 0
        var bits = 0
        var cursor = 0
        for (value in packedPrefix) {
            accumulator = (accumulator shl 7) or value
            bits += 7
            if (bits >= 8) {
                bits -= 8
                body[cursor++] = ((accumulator shr bits) and 0xFF).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        body[cursor] = (accumulator shl 7).toByte()
        body[44] = 0
        body[45] = 200.toByte()
        body[49] = 18
        body[56] = 50
        body[60] = 14
        return syntheticImportedFrame(body, "Solar Lead")
    }

    private fun syntheticImportedFrame(body: ByteArray, name: String): ByteArray {
        val packed = ArrayList<Byte>((body.size * 8 + 6) / 7)
        var accumulator = 0
        var bits = 0
        for (value in body) {
            accumulator = (accumulator shl 8) or (value.toInt() and 0xFF)
            bits += 8
            while (bits >= 7) {
                bits -= 7
                packed += ((accumulator shr bits) and 0x7F).toByte()
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        if (bits > 0) packed += ((accumulator shl (7 - bits)) and 0x7F).toByte()
        val size = body.size
        val header = byteArrayOf(0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A, 0x01, 0x02, 0, 0, 0, 0)
        header[9] = ((size shr 14) and 0x7F).toByte()
        header[10] = ((size shr 7) and 0x7F).toByte()
        header[11] = (size and 0x7F).toByte()
        val encoded = packed.toByteArray()
        val checksum = (encoded.sumOf { it.toInt() and 0x7F } and 0x7F).toByte()
        return header + name.toByteArray(Charsets.US_ASCII) + byteArrayOf(0, 1) +
            encoded + byteArrayOf(checksum, 0xF7.toByte())
    }
}
