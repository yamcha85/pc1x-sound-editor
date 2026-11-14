package it.giuseppe.pc1xcontrol.midi

import org.junit.Assert.*
import org.junit.Test

class PassiveMidiInventoryTest {
    @Test fun emptyMultiplePortsAndRemoval() {
        var devices = emptyList<InventoryDevice>()
        val model = PassiveMidiInventory(object : InventoryProvider { override fun snapshot() = devices })
        assertTrue(model.refresh().devices.isEmpty())
        devices = listOf(InventoryDevice(1, "Synthetic", "USB", 1, 1, listOf(
            InventoryPort(0, "input", "in", "unknown"), InventoryPort(0, "output", "out", "unknown"))),
            InventoryDevice(2, "Virtual", "Virtual", 0, 0, emptyList()))
        assertEquals(2, model.refresh().devices.size)
        assertEquals(2, model.refresh().devices.first().ports.size)
        devices = devices.drop(1)
        assertEquals("Virtual", model.refresh().devices.single().name)
    }
    @Test fun permissionAndPlatformErrorsAreExplicit() {
        val denied = PassiveMidiInventory(object : InventoryProvider { override fun snapshot(): List<InventoryDevice> = throw SecurityException() })
        assertTrue(denied.refresh().error!!.contains("denied"))
        val missing = PassiveMidiInventory(object : InventoryProvider { override fun snapshot(): List<InventoryDevice> = throw IllegalStateException() })
        assertTrue(missing.refresh().error!!.contains("unavailable"))
    }
}
