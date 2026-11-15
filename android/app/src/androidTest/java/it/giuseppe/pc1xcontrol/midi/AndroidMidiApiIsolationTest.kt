package it.giuseppe.pc1xcontrol.midi

import android.content.BroadcastReceiver
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbDeviceConnection
import android.hardware.usb.UsbEndpoint
import android.hardware.usb.UsbInterface
import android.hardware.usb.UsbManager
import android.media.midi.MidiDevice
import android.media.midi.MidiDeviceInfo
import android.media.midi.MidiManager
import android.media.midi.MidiOutputPort
import android.os.Bundle
import android.os.Handler
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import it.giuseppe.pc1xcontrol.pc1x.MidiStartupGate
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.mockito.Mockito
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Production classes against mocked framework services; no real MIDI/USB access. */
@RunWith(AndroidJUnit4::class)
class AndroidMidiApiIsolationTest {
    private class IsolatedContext(base: Context, val midi: MidiManager, val usb: UsbManager) : ContextWrapper(base) {
        override fun getSystemService(name: String): Any? = when (name) {
            Context.MIDI_SERVICE -> midi
            Context.USB_SERVICE -> usb
            else -> super.getSystemService(name)
        }
        override fun registerReceiver(receiver: BroadcastReceiver?, filter: IntentFilter?): Intent? = null
        override fun unregisterReceiver(receiver: BroadcastReceiver?) = Unit
    }
    private fun context(midi: MidiManager, usb: UsbManager) = IsolatedContext(InstrumentationRegistry.getInstrumentation().targetContext, midi, usb)
    private fun <T> mock(type: Class<T>): T = Mockito.mock(type)
    private fun await(label: String, condition: () -> Boolean) {
        val deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(8)
        while (System.nanoTime() < deadline) { if (condition()) return; Thread.sleep(20) }
        fail("Timed out waiting for $label")
    }
    @Test fun actualManagerColdStartAndOptInUseOnlyInjectedMidiService() {
        val platform = mock(MidiManager::class.java); val usb = mock(UsbManager::class.java)
        Mockito.doReturn(emptyArray<MidiDeviceInfo>()).`when`(platform).devices
        val manager = AndroidMidiManager(context(platform, usb))
        val gate = MidiStartupGate(object : MidiStartupGate.Transport {
            override fun connectReceiveOnly() = manager.start(receiveOnly = true)
            override fun disconnect() = manager.stop()
        })
        try {
            gate.onForeground()
            Mockito.verifyNoInteractions(platform, usb)
            assertTrue(gate.requestReceiveOnly()); assertTrue(gate.requestReceiveOnly())
            Mockito.verify(platform, Mockito.times(1)).registerDeviceCallback(Mockito.any(MidiManager.DeviceCallback::class.java), Mockito.any(Handler::class.java))
            Mockito.verify(platform, Mockito.never()).openDevice(Mockito.any(MidiDeviceInfo::class.java), Mockito.any(MidiManager.OnDeviceOpenedListener::class.java), Mockito.any(Handler::class.java))
            gate.onBackground()
            Mockito.verify(platform, Mockito.times(1)).unregisterDeviceCallback(Mockito.any(MidiManager.DeviceCallback::class.java))
            Mockito.verifyNoInteractions(usb)
            gate.onForeground()
            Mockito.verify(platform, Mockito.times(1)).registerDeviceCallback(Mockito.any(MidiManager.DeviceCallback::class.java), Mockito.any(Handler::class.java))
        } finally { gate.onBackground(); manager.close() }
    }
    @Test fun actualManagerRejectsOldOpenCallbackAndNeverOpensTransmitPort() {
        val platform = mock(MidiManager::class.java); val usb = mock(UsbManager::class.java)
        val info = mock(MidiDeviceInfo::class.java); val port = mock(MidiDeviceInfo.PortInfo::class.java)
        val stale = mock(MidiDevice::class.java); val current = mock(MidiDevice::class.java); val rx = mock(MidiOutputPort::class.java)
        Mockito.doReturn(42).`when`(info).id
        Mockito.doReturn(Bundle().apply { putString(MidiDeviceInfo.PROPERTY_NAME, "Synthetic MIDI") }).`when`(info).properties
        Mockito.doReturn(arrayOf(port)).`when`(info).ports
        Mockito.doReturn(MidiDeviceInfo.PortInfo.TYPE_OUTPUT).`when`(port).type
        Mockito.doReturn(0).`when`(port).portNumber
        Mockito.doReturn("RX").`when`(port).name
        Mockito.doReturn(arrayOf(info)).`when`(platform).devices
        Mockito.doReturn(rx).`when`(current).openOutputPort(0)
        val callbacks = CopyOnWriteArrayList<MidiManager.OnDeviceOpenedListener>()
        Mockito.doAnswer { invocation -> callbacks.add(invocation.getArgument(1)); null }.`when`(platform)
            .openDevice(Mockito.any(MidiDeviceInfo::class.java), Mockito.any(MidiManager.OnDeviceOpenedListener::class.java), Mockito.any(Handler::class.java))
        val manager = AndroidMidiManager(context(platform, usb))
        try {
            manager.start(receiveOnly = true); await("first callback") { callbacks.size == 1 }
            manager.stop(); manager.start(receiveOnly = true); await("second callback") { callbacks.size == 2 }
            callbacks[0].onDeviceOpened(stale)
            Mockito.verify(stale, Mockito.times(1)).close()
            Mockito.verify(stale, Mockito.never()).openOutputPort(Mockito.anyInt())
            callbacks[1].onDeviceOpened(current)
            Mockito.verify(current, Mockito.timeout(8000).times(1)).openOutputPort(0)
            await("receive port ready") { manager.state.value.receiveReady }
            Mockito.verify(current, Mockito.never()).openInputPort(Mockito.anyInt())
            Mockito.verifyNoInteractions(usb)
            manager.stop()
            Mockito.verify(current, Mockito.timeout(8000).times(1)).close()
            Mockito.verify(rx, Mockito.timeout(8000).times(1)).close()
        } finally { manager.close() }
    }
    @Test fun actualDirectUsbCloseDuringClaimReleasesMockConnectionOnce() {
        val midi = mock(MidiManager::class.java); val usb = mock(UsbManager::class.java)
        val device = mock(UsbDevice::class.java); val iface = mock(UsbInterface::class.java)
        val input = mock(UsbEndpoint::class.java); val output = mock(UsbEndpoint::class.java)
        val conn = mock(UsbDeviceConnection::class.java)
        Mockito.doReturn(true).`when`(usb).hasPermission(device)
        Mockito.doReturn(1).`when`(device).interfaceCount
        Mockito.doReturn(iface).`when`(device).getInterface(0)
        Mockito.doReturn(UsbConstants.USB_CLASS_AUDIO).`when`(iface).interfaceClass
        Mockito.doReturn(3).`when`(iface).interfaceSubclass
        Mockito.doReturn(2).`when`(iface).endpointCount
        Mockito.doReturn(input).`when`(iface).getEndpoint(0)
        Mockito.doReturn(output).`when`(iface).getEndpoint(1)
        Mockito.doReturn(UsbConstants.USB_ENDPOINT_XFER_BULK).`when`(input).type
        Mockito.doReturn(UsbConstants.USB_ENDPOINT_XFER_BULK).`when`(output).type
        Mockito.doReturn(UsbConstants.USB_DIR_IN).`when`(input).direction
        Mockito.doReturn(UsbConstants.USB_DIR_OUT).`when`(output).direction
        Mockito.doReturn(conn).`when`(usb).openDevice(device)
        val entered = CountDownLatch(1); val resume = CountDownLatch(1); val ready = CountDownLatch(1)
        Mockito.doAnswer { entered.countDown(); check(resume.await(8, TimeUnit.SECONDS)); true }.`when`(conn).claimInterface(iface, true)
        val direct = DirectUsbMidi(context(midi, usb), {}, { ready.countDown() }, { }, { }, receiveOnly = true)
        try {
            direct.open(device); assertTrue(entered.await(8, TimeUnit.SECONDS))
            direct.close(); resume.countDown()
            Mockito.verify(conn, Mockito.timeout(8000).times(1)).releaseInterface(iface)
            Mockito.verify(conn, Mockito.timeout(8000).times(1)).close()
            assertEquals(1L, ready.count)
            Mockito.verify(conn, Mockito.times(1)).claimInterface(iface, true)
            Mockito.verifyNoMoreInteractions(conn)
            Mockito.verifyNoInteractions(midi)
        } finally { resume.countDown(); direct.close() }
    }
}
