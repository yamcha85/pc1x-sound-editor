package it.giuseppe.pc1xcontrol.ui

import androidx.activity.ComponentActivity
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.test.ext.junit.runners.AndroidJUnit4
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticsCounter
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/** Android instrumentation of the real gate/UI with a fake transport: no MIDI/USB APIs. */
@RunWith(AndroidJUnit4::class)
class MidiLifecycleEmulatorTest {
    @get:Rule val compose = createAndroidComposeRule<ComponentActivity>()
    private class FakeTransport : MidiStartupGate.Transport {
        var connects = 0
        var closes = 0
        var simulatedDeviceOpens = 0
        var simulatedRxOpens = 0
        var simulatedTxOpens = 0
        override fun connectReceiveOnly() { connects++; simulatedDeviceOpens++; simulatedRxOpens++ }
        override fun disconnect() { closes++ }
    }
    @Composable private fun Harness(gate: MidiStartupGate) {
        val owner = LocalLifecycleOwner.current
        val state by gate.state.collectAsState()
        DisposableEffect(owner) {
            val observer = LifecycleEventObserver { _, event ->
                when (event) {
                    Lifecycle.Event.ON_START -> gate.onForeground()
                    Lifecycle.Event.ON_STOP -> gate.onBackground()
                    else -> Unit
                }
            }
            owner.lifecycle.addObserver(observer)
            onDispose { owner.lifecycle.removeObserver(observer) }
        }
        MaterialTheme { MidiReceiveOnlyOptInPanel(state, false, { gate.requestReceiveOnly() }, { gate.disconnect() }) }
    }
    @Test fun coldStartOptInBackgroundAndResumeRequireNewConsent() {
        val transport = FakeTransport(); val gate = MidiStartupGate(transport)
        compose.setContent { Harness(gate) }
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").assertIsDisplayed()
        compose.runOnIdle { assertEquals(0, transport.connects); assertEquals(0, transport.simulatedDeviceOpens); assertEquals(0, transport.simulatedRxOpens); assertEquals(0, transport.simulatedTxOpens) }
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").performClick()
        compose.runOnIdle { assertEquals(1, transport.connects); assertEquals(1, transport.simulatedRxOpens); assertEquals(0, transport.simulatedTxOpens); assertTrue(gate.requestReceiveOnly()); assertEquals(1, transport.connects) }
        compose.activityRule.scenario.moveToState(Lifecycle.State.CREATED)
        assertEquals(1, transport.closes); assertFalse(gate.state.value.receiveOnlyRequested)
        compose.activityRule.scenario.moveToState(Lifecycle.State.RESUMED)
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").assertIsDisplayed()
        compose.runOnIdle { assertEquals(1, transport.connects); assertFalse(gate.state.value.receiveOnlyRequested) }
        compose.onNodeWithText("ENABLE MIDI RECEIVE ONLY").performClick()
        compose.runOnIdle { assertEquals(2, transport.connects); assertEquals(0, transport.simulatedTxOpens) }
    }
    @Test fun delayedOldCounterEventAfterRestartIsIgnored() {
        val counter = RxDiagnosticsCounter(); counter.begin(1)
        val ready = CountDownLatch(1); val release = CountDownLatch(1)
        val old = Thread { ready.countDown(); if (release.await(3, TimeUnit.SECONDS)) counter.accept(1, 0x90) }
        old.start(); assertTrue(ready.await(3, TimeUnit.SECONDS))
        counter.end(1); counter.begin(2); release.countDown(); old.join(3000)
        assertFalse(old.isAlive); assertEquals(0, counter.state.value.total)
        counter.accept(2, 0x90); assertEquals(1, counter.state.value.total)
    }
    @Test fun fakeUsbOpenClosedWhilePendingReleasesResourceWithoutReady() {
        val acquired = CountDownLatch(1); val resume = CountDownLatch(1)
        val lock = Any(); var active = true
        val resourcesOpened = AtomicInteger(); val resourcesClosed = AtomicInteger(); val ready = AtomicInteger()
        val worker = Thread {
            resourcesOpened.incrementAndGet(); acquired.countDown()
            if (resume.await(3, TimeUnit.SECONDS)) synchronized(lock) {
                if (!active) resourcesClosed.incrementAndGet() else ready.incrementAndGet()
            }
        }
        worker.start(); assertTrue(acquired.await(3, TimeUnit.SECONDS))
        synchronized(lock) { active = false }; resume.countDown(); worker.join(3000)
        assertFalse(worker.isAlive); assertEquals(1, resourcesOpened.get()); assertEquals(1, resourcesClosed.get()); assertEquals(0, ready.get())
    }
}
