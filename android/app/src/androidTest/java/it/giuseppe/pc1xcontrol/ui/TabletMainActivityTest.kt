package it.giuseppe.pc1xcontrol.ui

import android.content.pm.ActivityInfo
import android.content.res.Configuration
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.util.Log
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.text.TextLayoutResult
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import it.giuseppe.pc1xcontrol.MainActivity
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Offline-only navigation on an isolated emulator; no MIDI opt-in or Program selection. */
@RunWith(AndroidJUnit4::class)
class TabletMainActivityTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private fun orientation(request: Int, expected: Int) {
        compose.activity.runOnUiThread { compose.activity.requestedOrientation = request }
        compose.waitUntil(15_000) { compose.activity.resources.configuration.orientation == expected }
        compose.waitForIdle()
        // Wait for the system rotation animation as well as Compose's layout pass.
        SystemClock.sleep(1200)
        val dm = compose.activity.resources.displayMetrics
        val config = compose.activity.resources.configuration
        Log.i("TABLET_QA", "orientation=$expected pixels=${dm.widthPixels}x${dm.heightPixels} density=${dm.densityDpi} screenDp=${config.screenWidthDp}x${config.screenHeightDp}")
        assertTrue("Tablet width must be at least 600 dp", config.screenWidthDp >= 600)
    }
    private fun screenshot(name: String) {
        compose.waitForIdle()
        require(name.matches(Regex("tablet-[a-z-]+\\.png")))
        val command = "screencap -p /data/local/tmp/$name"
        val result = ParcelFileDescriptor.AutoCloseInputStream(
            InstrumentationRegistry.getInstrumentation().uiAutomation.executeShellCommand(command)
        ).bufferedReader().use { it.readText() }
        val listing = ParcelFileDescriptor.AutoCloseInputStream(
            InstrumentationRegistry.getInstrumentation().uiAutomation.executeShellCommand("ls -l /data/local/tmp/$name")
        ).bufferedReader().use { it.readText() }
        assertTrue("Emulator screenshot failed: $result $listing", listing.trimStart().startsWith("-") && listing.contains(name))
    }
    private fun assertFullyVisibleText(label: String) {
        val layouts = mutableListOf<TextLayoutResult>()
        val action = compose.onNodeWithText(label, useUnmergedTree = true)
            .fetchSemanticsNode().config[SemanticsActions.GetTextLayoutResult].action
        assertTrue("Text layout unavailable: $label", action?.invoke(layouts) == true && layouts.isNotEmpty())
        assertEquals("Text is truncated: $label", label.length, layouts.last().getLineEnd(0, visibleEnd = true))
    }
    private fun openSysEx() {
        compose.onNodeWithText("ADVANCED").performClick()
        compose.onNodeWithText("SYSEX", substring = false).performClick()
        compose.onNodeWithText("COMPARE LOCAL PROGRAMS · READ ONLY").performScrollTo().assertIsDisplayed()
    }
    @Test fun tabletPortraitLandscapeNavigationAndPrivateSyntheticRestore() {
        orientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE, Configuration.ORIENTATION_LANDSCAPE)
        compose.onNodeWithText("PROGRAM BROWSER").assertIsDisplayed()
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
        compose.onNodeWithText("Orchestra", substring = false).performClick()
        compose.onNodeWithText("Orchestra · 128 sounds").assertIsDisplayed()
        screenshot("tablet-browser-landscape.png")
        openSysEx()
        compose.onNodeWithText("CHOOSE A").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("CHOOSE B").performScrollTo().assertIsDisplayed()
        screenshot("tablet-diff-landscape.png")
        compose.onNodeWithText("OPEN SIMULATION").performScrollTo().performClick()
        compose.waitUntil(10_000) {
            compose.onAllNodes(
                hasText("New session: no saved simulation.") or hasText("Saved simulation restored.")
            ).fetchSemanticsNodes().isNotEmpty()
        }
        // Tests may be rerun on a tablet that already contains the synthetic archive
        // from a previous run. Reset the in-memory draft so assertions stay repeatable.
        compose.onNodeWithText("RESET", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("Synthetic slots: 0 / 0 / 0 / 0").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("CHANGE SLOT 1").performScrollTo().performClick()
        compose.onNodeWithText("Synthetic slots: 1 / 0 / 0 / 0").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("UNDO").performScrollTo().performClick()
        compose.onNodeWithText("Synthetic slots: 0 / 0 / 0 / 0").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("REDO").performScrollTo().performClick()
        compose.onNodeWithText("Synthetic slots: 1 / 0 / 0 / 0").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("SAVE", substring = false).performScrollTo().performClick()
        compose.waitUntil(10_000) { compose.onAllNodes(hasText("Synthetic simulation saved privately.")).fetchSemanticsNodes().isNotEmpty() }
        orientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT, Configuration.ORIENTATION_PORTRAIT)
        compose.onNodeWithText("CHOOSE A").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("CHOOSE B").performScrollTo().assertIsDisplayed()
        screenshot("tablet-diff-portrait.png")
        compose.activityRule.scenario.recreate()
        compose.waitForIdle()
        orientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT, Configuration.ORIENTATION_PORTRAIT)
        // The SysEx screen is vertically scrolled before Activity recreation.
        // Scroll to the status/header instead of assuming it remains in viewport.
        compose.onNodeWithText("OFFLINE", substring = false).performScrollTo().assertIsDisplayed()
        assertFullyVisibleText("ADVANCED CONTROL")
        assertFullyVisibleText("ARPEGGIATOR")
        assertFullyVisibleText("PROGRAMS")
        compose.onNodeWithText("COMPARE LOCAL PROGRAMS · READ ONLY").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("PROGRAMS", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("Orchestra · 128 sounds").assertIsDisplayed()
        screenshot("tablet-browser-portrait.png")
        compose.onNodeWithText("Primary", substring = false).performClick()
        for (label in listOf("PIANOS", "E-PIANOS", "KEYS/CLAV", "DRUM/PERC")) {
            val layouts = mutableListOf<TextLayoutResult>()
            val action = compose.onNodeWithText(label, useUnmergedTree = true)
                .fetchSemanticsNode().config[SemanticsActions.GetTextLayoutResult].action
            assertTrue("Page label layout unavailable: $label", action?.invoke(layouts) == true && layouts.isNotEmpty())
            val visible = layouts.last().getLineEnd(0, visibleEnd = true)
            Log.i("TABLET_QA", "pageLabel=$label visibleCharacters=$visible length=${label.length}")
            assertEquals("Portrait page label is truncated: $label", label.length, visible)
        }
        openSysEx()
        compose.onNodeWithText("OPEN SIMULATION").performScrollTo().performClick()
        compose.waitUntil(10_000) { compose.onAllNodes(hasText("Saved simulation restored.")).fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Synthetic slots: 1 / 0 / 0 / 0").performScrollTo().assertIsDisplayed()
        screenshot("tablet-history-portrait.png")
    }
    @Test fun navigationRestoresInLandscapeAndManualResetWorks() {
        orientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE, Configuration.ORIENTATION_LANDSCAPE)
        // A newly launched Activity has no saved navigation bundle.
        compose.onNodeWithText("Primary · 128 sounds").assertIsDisplayed()
        compose.onNodeWithText("Orchestra", substring = false).performClick()
        compose.onNodeWithText("ADVANCED").performClick()
        compose.onNodeWithText("MIDI SETUP", substring = false).performClick()
        compose.activityRule.scenario.recreate()
        compose.waitForIdle()
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
        compose.onNodeWithText("MANUAL PROGRAM").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("PROGRAMS", substring = false).performScrollTo().performClick()
        compose.onNodeWithText("Orchestra · 128 sounds").assertIsDisplayed()
        compose.onNodeWithText("Primary", substring = false).performClick()
        compose.activityRule.scenario.recreate()
        compose.waitForIdle()
        compose.onNodeWithText("Primary · 128 sounds").assertIsDisplayed()
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
    }

    @Test fun parameterCatalogIsReachableOfflineFromBrowser() {
        orientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE, Configuration.ORIENTATION_LANDSCAPE)
        // The prior instrumentation test may have left saveable navigation in Advanced.
        if (compose.onAllNodesWithText("ADVANCED CONTROL", substring = false).fetchSemanticsNodes().isNotEmpty()) {
            compose.onNodeWithText("PROGRAMS", substring = false).performScrollTo().performClick()
        }
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
        compose.onNodeWithText("ADVANCED", substring = false).performClick()
        // On compact/tablet layout the tab's visible label is shortened to PARAMS.
        compose.onNodeWithText("PARAMS", substring = false).performClick()
        compose.onNodeWithText("READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("PROGRAM IDENTITY UNKNOWN", substring = true).performScrollTo().assertIsDisplayed()
        screenshot("tablet-parameters-landscape.png")
    }

    @Test fun aboutDiagnosticsAreLocalAndDoNotOpenMidi() {
        orientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE, Configuration.ORIENTATION_LANDSCAPE)
        compose.onNodeWithText("ADVANCED").performClick()
        compose.onNodeWithText("ABOUT", substring = false).performClick()
        compose.onNodeWithText("APP & DEVICE").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Source commit:", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Android API:", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Startup mode: OFFLINE.", substring = true).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
    }

    @Test fun soundTestTabShowsTwoBlockedSoundsWithoutOpeningFiles() {
        orientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE, Configuration.ORIENTATION_LANDSCAPE)
        compose.onNodeWithText("ADVANCED", substring = false).performClick()
        compose.onNodeWithText("SOUND TEST", substring = false).performClick()
        compose.onNodeWithText("Solar Lead · User 001", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Aurora Lead", substring = false).performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("PC1X-044 preflight", substring = true).performScrollTo().assertIsDisplayed()
        assertEquals(2, compose.onAllNodesWithText("STATUS · NOT READY", substring = true).fetchSemanticsNodes().size)
        screenshot("tablet-two-sound-test-landscape.png")
        compose.onNodeWithText("OFFLINE", substring = false).assertIsDisplayed()
    }

}
