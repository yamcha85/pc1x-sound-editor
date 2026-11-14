package it.giuseppe.pc1xcontrol.midi

/** Platform-independent, read-only view of devices Android exposes. */
internal data class InventoryPort(val number: Int, val direction: String, val name: String, val status: String)
internal data class InventoryDevice(val id: Int, val name: String, val type: String, val inputs: Int, val outputs: Int, val ports: List<InventoryPort>)
internal interface InventoryProvider { fun snapshot(): List<InventoryDevice> }
internal class PassiveMidiInventory(private val provider: InventoryProvider) {
    data class State(val devices: List<InventoryDevice> = emptyList(), val error: String? = null)
    fun refresh(): State = try { State(devices = provider.snapshot()) }
    catch (_: SecurityException) { State(error = "MIDI inventory unavailable: Android denied access.") }
    catch (_: RuntimeException) { State(error = "MIDI inventory unavailable on this device.") }
}
