package it.giuseppe.pc1xcontrol.midi

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbDeviceConnection
import android.hardware.usb.UsbEndpoint
import android.hardware.usb.UsbInterface
import android.hardware.usb.UsbManager
import android.os.Build
import android.util.Log
import java.io.IOException
import java.util.concurrent.Executors

/** Compatibility transport for CH345 only. All USB traffic stays on the Android device. */
class DirectUsbMidi(
    private val context: Context,
    private val onBytes: (ByteArray) -> Unit,
    private val onReady: () -> Unit,
    private val onError: (String) -> Unit,
    private val onDetached: () -> Unit,
    private val onPermissionRequested: () -> Unit = {},
    private val onPermissionResolved: () -> Unit = {},
    private val receiveOnly: Boolean = true,
) : AutoCloseable {
    private val manager = context.getSystemService(UsbManager::class.java)
    private val worker = Executors.newSingleThreadExecutor()
    private val permissionAction = "${context.packageName}.USB_MIDI_PERMISSION"
    @Volatile private var active = true
    @Volatile private var connection: UsbDeviceConnection? = null
    private var claimedInterface: UsbInterface? = null
    private var output: UsbEndpoint? = null
    private var registered = false
    private var requestedDevice: UsbDevice? = null

    private val permissionReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (!active) return
            if (intent.action == UsbManager.ACTION_USB_DEVICE_DETACHED) {
                val detached = intent.getParcelableExtra<UsbDevice>(UsbManager.EXTRA_DEVICE)
                if (detached?.deviceName == requestedDevice?.deviceName) {
                    close()
                    onDetached()
                }
                return
            }
            if (intent.action != permissionAction) return
            val device = requestedDevice ?: return
            onPermissionResolved()
            if (manager.hasPermission(device)) worker.execute { openPermitted(device) }
            else onError("USB access denied: reopen the app and allow access")
        }
    }

    fun open(device: UsbDevice) {
        requestedDevice = device
        if (manager.hasPermission(device)) {
            registerDetachReceiver()
            worker.execute { openPermitted(device) }
        } else {
            registerDetachReceiver()
            val intent = Intent(permissionAction).setPackage(context.packageName)
            val permissionIntent = PendingIntent.getBroadcast(context, 0, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            Log.i(AndroidMidiManager.TAG, "USB direct: requesting user permission")
            onPermissionRequested()
            manager.requestPermission(device, permissionIntent)
        }
    }

    private fun registerDetachReceiver() {
        if (registered) return
        val filter = IntentFilter().apply {
            addAction(permissionAction)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }
        if (Build.VERSION.SDK_INT >= 33) {
            context.registerReceiver(permissionReceiver, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            @Suppress("UnspecifiedRegisterReceiverFlag")
            context.registerReceiver(permissionReceiver, filter)
        }
        registered = true
    }

    private fun openPermitted(device: UsbDevice) {
        if (!active) return
        var opened: UsbDeviceConnection? = null
        try {
            val usbInterface = (0 until device.interfaceCount).map(device::getInterface).first {
                it.interfaceClass == UsbConstants.USB_CLASS_AUDIO && it.interfaceSubclass == 3
            }
            val endpoints = (0 until usbInterface.endpointCount).map(usbInterface::getEndpoint)
                .filter { it.type == UsbConstants.USB_ENDPOINT_XFER_BULK }
            val input = endpoints.first { it.direction == UsbConstants.USB_DIR_IN }
            val out = if (receiveOnly) null else endpoints.first { it.direction == UsbConstants.USB_DIR_OUT }
            opened = manager.openDevice(device) ?: throw IOException("USB openDevice failed")
            Log.i(AndroidMidiManager.TAG, "USB direct: claiming MIDI interface ${usbInterface.id}")
            check(opened.claimInterface(usbInterface, true)) { "USB MIDI interface claim failed" }
            synchronized(this) {
                if (!active) { opened.releaseInterface(usbInterface); opened.close(); return }
                claimedInterface = usbInterface
                output = out
                connection = opened
            }
            Log.i(AndroidMidiManager.TAG, "USB direct READY: RX endpoint=${input.address} TX endpoint=${out?.address ?: "disabled"}")
            onReady()
            val liveConnection = opened
            Thread({ readLoop(liveConnection, input) }, "PC1X-USB-RX").start()
        } catch (error: Exception) {
            opened?.close()
            if (active) onError("Direct USB: ${error.message}")
        }
    }

    private fun readLoop(usb: UsbDeviceConnection, endpoint: UsbEndpoint) {
        val buffer = ByteArray(endpoint.maxPacketSize)
        val codec = UsbMidiPackets(ch345 = true)
        while (active && connection === usb) {
            val count = usb.bulkTransfer(endpoint, buffer, buffer.size, 200)
            if (count > 0) {
                val bytes = codec.decode(buffer, count)
                if (bytes.isNotEmpty()) onBytes(bytes)
            }
        }
    }

    @Synchronized
    fun send(message: ByteArray, cable: Int) {
        if (receiveOnly) throw IOException("Direct USB MIDI transmission disabled in receive-only mode")
        val usb = connection ?: throw IOException("USB direct port is not open")
        val endpoint = output ?: throw IOException("USB output missing")
        // CH345 requires one 4-byte event per USB transfer (Linux snd-usb-midi quirk).
        for (packet in UsbMidiPackets.encode(message, cable)) {
            val sent = usb.bulkTransfer(endpoint, packet, packet.size, 1_000)
            if (sent != packet.size) throw IOException("USB write failed: $sent/${packet.size}")
        }
    }

    @Synchronized
    override fun close() {
        active = false
        if (registered) { context.unregisterReceiver(permissionReceiver); registered = false }
        val usb = connection
        connection = null
        claimedInterface?.let { usb?.releaseInterface(it) }
        usb?.close()
        worker.shutdown()
    }
}
