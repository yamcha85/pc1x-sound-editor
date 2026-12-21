package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.Column
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramImport
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ParameterCatalogPanelTabletTest {
    @get:Rule val compose = createComposeRule()

    private fun syntheticImportedSession() : it.giuseppe.pc1xcontrol.pc1x.OfflineEditSession {
        val body = ByteArray(1218)
        body[452] = 0xA5.toByte()
        body[453] = 0x5C
        val size = body.size
        val prefix = byteArrayOf(
            0xF0.toByte(), 0x07, 0x00, 0x78, 0x09, 0x01, 0x0A, 0x01, 0x02,
            ((size shr 14) and 0x7f).toByte(), ((size shr 7) and 0x7f).toByte(), (size and 0x7f).toByte(),
            0x00,
        ) + "Synthetic".toByteArray(Charsets.US_ASCII) + byteArrayOf(0x00, 0x01)
        val packed = ArrayList<Byte>()
        var accumulator = 0
        var bits = 0
        for (byte in body) {
            accumulator = (accumulator shl 8) or (byte.toInt() and 0xff)
            bits += 8
            while (bits >= 7) {
                bits -= 7
                packed.add(((accumulator shr bits) and 0x7f).toByte())
                accumulator = accumulator and ((1 shl bits) - 1)
            }
        }
        if (bits > 0) packed.add(((accumulator shl (7 - bits)) and 0x7f).toByte())
        val payload = packed.toByteArray()
        val checksum = (payload.sumOf { it.toInt() and 0x7f } and 0x7f).toByte()
        val frame = prefix + payload + byteArrayOf(checksum, 0xF7.toByte())
        return (ResearchProgramImport.parse(frame) as ResearchProgramImport.Result.Success).session
    }

    @Test fun catalogAndInvalidProposalAreReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE", substring = true).assertExists()
        compose.onNodeWithText("ALGORITHM UNKNOWN  ›  BLOCK UNKNOWN").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("CATALOG CATEGORY FILTER: ALL").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("CANDIDATE NOT SELECTED").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("External JSON proposal").performClick()
        compose.onNodeWithText("Paste proposal JSON").performScrollTo().performTextInput("not json")
        compose.onNodeWithText("Preview", useUnmergedTree = true).performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Invalid JSON", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Clear").performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).assertDoesNotExist()
    }
    @Test fun emptySearchAndLongDocumentationRemainReachable() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("Search ID, name or category").performScrollTo().performTextInput("no-such-pc1x-candidate")
        compose.onNodeWithText("0 fields · page 1/1").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("DOCUMENTED CONTROLS", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("No fallback to User or other banks", substring = true).performScrollTo().assertIsDisplayed()
    }
    @Test fun searchAndLayerDetailsAreReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("Search ID, name or category").performScrollTo().performTextInput("keymap_id_candidate")
        compose.onNodeWithText("1 fields · page 1/1").performScrollTo().assertIsDisplayed()
        compose.onAllNodesWithText("keymap_id_candidate", substring = true)
            .get(1) // The first match is the search field's entered text; the second is the result card.
            .performScrollTo()
            .performClick()
        compose.onNodeWithText("CANDIDATE ID: keymap_id_candidate").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Current raw: UNKNOWN · no Program imported", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Editing unavailable:", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("catalog-layer-2").performScrollTo().performClick()
        compose.onAllNodesWithText("keymap_id_candidate", substring = true).get(1).performScrollTo().performClick()
        compose.onNodeWithText("684, 685", substring = true).performScrollTo().assertIsDisplayed()
    }

    @Test fun importedProgramShowsExactCandidateBytesWithoutInterpretingThem() {
        val session = syntheticImportedSession()
        compose.setContent {
            MaterialTheme {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    ParameterCatalogPanel(importedSession = session)
                }
            }
        }
        compose.onNodeWithText("Local frame checksum validated", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Program identity, model, OS and PC1X applicability remain UNKNOWN.", substring = true)
            .performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("ALGORITHM UNKNOWN  ›  BLOCK UNKNOWN").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Search ID, name or category").performScrollTo().performTextInput("keymap_id_candidate")
        compose.onAllNodesWithText("keymap_id_candidate", substring = true).get(1).performScrollTo().performClick()
        compose.onNodeWithText("CANDIDATE ID: keymap_id_candidate").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Observed raw bytes: A5 5C", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Body offsets: 452, 453", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE", substring = true).assertExists()
    }

    @Test fun evidenceOsAndAccessFiltersKeepEveryFieldReadOnly() {
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("PROGRAM IDENTITY UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("OS: All", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("PC1X OS 2.02 untested", substring = false).performClick()
        compose.onNodeWithText("56 fields · page 1/10", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Evidence: All", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("PC2 editor", substring = false).performClick()
        compose.onNodeWithText("Evidence tags describe source material", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Access: read-only", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("Writable only", substring = false).performClick()
        compose.onNodeWithText("0 fields · page 1/1", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Access: writable", substring = true).performScrollTo().performClick()
        compose.onNodeWithText("Read-only only", substring = false).performClick()
        compose.onNodeWithText("56 fields · page 1/10", substring = false).performScrollTo().assertIsDisplayed()
    }

    @Test fun syntheticExternalJsonShowsBlockedPreview() {
        val proposal = InstrumentationRegistry.getInstrumentation().context.assets
            .open("external-patch-synthetic.json").bufferedReader().use { it.readText() }
        compose.setContent { MaterialTheme { Column(Modifier.verticalScroll(rememberScrollState())) { ParameterCatalogPanel() } } }
        compose.onNodeWithText("External JSON proposal").performClick()
        compose.onNodeWithText("Paste proposal JSON").performScrollTo().performTextInput(proposal)
        compose.onNodeWithText("Preview", useUnmergedTree = true).performScrollTo().performClick()
        compose.onNodeWithText("NOT APPLICABLE", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Current value and range UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("not authorized", substring = true).performScrollTo().assertIsDisplayed()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        // Dismiss the on-screen keyboard so the screenshot captures the preview findings.
        ParcelFileDescriptor.AutoCloseInputStream(
            instrumentation.uiAutomation.executeShellCommand("input keyevent 4")
        ).close()
        SystemClock.sleep(500)
        val screenshotName = "tablet-json-preview-landscape.png"
        ParcelFileDescriptor.AutoCloseInputStream(
            instrumentation.uiAutomation.executeShellCommand("screencap -p /data/local/tmp/$screenshotName")
        ).close()
    }
}
