package it.giuseppe.pc1xcontrol.midi

import android.content.Context
import android.media.midi.MidiDeviceInfo
import android.media.midi.MidiDeviceStatus
import android.media.midi.MidiManager
import android.os.Handler
import android.os.Looper

/** Discovery only: never opens a device or port and never sends or receives data. */
internal class AndroidPassiveMidiInventory(context: Context) : InventoryProvider, AutoCloseable {
    private val manager = context.getSystemService(MidiManager::class.java)
    private val statuses = mutableMapOf<Int, MidiDeviceStatus>()
    private var registered = false
    private var changed: (() -> Unit)? = null
    private val callback = object : MidiManager.DeviceCallback() {
        override fun onDeviceAdded(device: MidiDeviceInfo) { changed?.invoke() }
        override fun onDeviceRemoved(device: MidiDeviceInfo) { statuses.remove(device.id); changed?.invoke() }
        override fun onDeviceStatusChanged(status: MidiDeviceStatus) { statuses[status.deviceInfo.id] = status; changed?.invoke() }
    }
    fun start(onChanged: () -> Unit) {
        val service = manager ?: throw IllegalStateException("MIDI unavailable")
        if (registered) return
        changed = onChanged
        try { service.registerDeviceCallback(callback, Handler(Looper.getMainLooper())); registered = true }
        catch (e: RuntimeException) { changed = null; throw e }
    }
    override fun snapshot(): List<InventoryDevice> {
        val service = manager ?: throw IllegalStateException("MIDI unavailable")
        return service.devices.map { info ->
            val status = statuses[info.id]
            InventoryDevice(info.id, info.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "Unnamed MIDI device",
                when (info.type) { MidiDeviceInfo.TYPE_USB -> "USB"; MidiDeviceInfo.TYPE_BLUETOOTH -> "Bluetooth"; MidiDeviceInfo.TYPE_VIRTUAL -> "Virtual"; else -> "Other" },
                info.inputPortCount, info.outputPortCount, info.ports.map { port ->
                    val input = port.type == MidiDeviceInfo.PortInfo.TYPE_INPUT
                    val open = if (status == null) "open status unknown" else if (input) {
                        if (status.isInputPortOpen(port.portNumber)) "open" else "closed"
                    } else if (status.getOutputPortOpenCount(port.portNumber) > 0) "open" else "closed"
                    InventoryPort(port.portNumber, if (input) "Device input (app sends)" else "Device output (app receives)", port.name ?: "Unnamed port", open)
                })
        }
    }
    override fun close() {
        changed = null
        if (registered) { registered = false; manager?.unregisterDeviceCallback(callback) }
        statuses.clear()
    }
}
