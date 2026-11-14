package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

/** Fake counts are transport-entry calls only, not an Android hardware test. */
class MidiStartupGateTest {
    private class Fake : MidiStartupGate.Transport {
        var connectCalls = 0
        var disconnectCalls = 0
        var deviceOpens = 0
        var receivePortOpens = 0
        var transmitPortOpens = 0
        var deny = false

        override fun connectReceiveOnly() {
            connectCalls++
            if (deny) throw SecurityException("denied")
            deviceOpens++
            receivePortOpens++
            // A receive-only session never opens a MIDI input (app transmission) port.
        }
        override fun disconnect() { disconnectCalls++ }
        fun hotPlug() { /* device callback is not installed until opt-in; no opener */ }
    }

    @Test fun coldStartAndHotPlugNeverOpenAnyPortWithoutOptIn() {
        val fake = Fake()
        val gate = MidiStartupGate(fake)
        assertFalse(gate.state.value.foreground)
        assertFalse(gate.requestReceiveOnly())
        gate.onForeground()
        fake.hotPlug()
        gate.onForeground()
        assertEquals(0, fake.connectCalls)
        assertEquals(0, fake.deviceOpens)
        assertEquals(0, fake.receivePortOpens)
        assertEquals(0, fake.transmitPortOpens)
        assertFalse(gate.state.value.receiveOnlyRequested)
    }

    @Test fun onlyExplicitOptInStartsReceiveOnlyAndStopRequiresNewConsent() {
        val fake = Fake()
        val gate = MidiStartupGate(fake)
        gate.onForeground()
        assertTrue(gate.requestReceiveOnly())
        assertTrue(gate.requestReceiveOnly())
        assertEquals(1, fake.connectCalls)
        assertEquals(1, fake.deviceOpens)
        assertEquals(1, fake.receivePortOpens)
        assertEquals(0, fake.transmitPortOpens)
        gate.onBackground()
        assertEquals(1, fake.disconnectCalls)
        assertFalse(gate.state.value.receiveOnlyRequested)
        gate.onForeground()
        fake.hotPlug()
        assertEquals(1, fake.connectCalls)
        assertEquals(0, fake.transmitPortOpens)
        assertTrue(gate.requestReceiveOnly())
        assertEquals(2, fake.connectCalls)
        gate.disconnect()
        assertEquals(2, fake.disconnectCalls)
        assertFalse(gate.state.value.receiveOnlyRequested)
    }

    @Test fun deniedPermissionKeepsGateOfflineAndDisconnectsAttempt() {
        val fake = Fake().apply { deny = true }
        val gate = MidiStartupGate(fake)
        gate.onForeground()
        assertFalse(gate.requestReceiveOnly())
        assertEquals(1, fake.connectCalls)
        assertEquals(1, fake.disconnectCalls)
        assertEquals(0, fake.deviceOpens)
        assertEquals(0, fake.transmitPortOpens)
        assertFalse(gate.state.value.receiveOnlyRequested)
        assertTrue(gate.state.value.error!!.contains("denied"))
        gate.onBackground()
        gate.onForeground()
        assertNull(gate.state.value.error)
        assertEquals(1, fake.connectCalls)
    }
}
