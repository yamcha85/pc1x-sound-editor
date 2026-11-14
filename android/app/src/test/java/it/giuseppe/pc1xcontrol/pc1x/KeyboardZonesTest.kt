package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class KeyboardZonesTest {
    @Test
    fun `range learner captures two keys and orders the limits`() {
        val states = mutableListOf<RangeLearnState>()
        val learner = KeyboardRangeLearner { states += it }
        learner.begin(2)

        assertTrue(learner.onMidiMessage(byteArrayOf(0x90.toByte(), 72, 100)))
        assertEquals(RangeLearnPhase.WAITING_HIGH, learner.state.phase)
        assertEquals(72, learner.state.firstNote)
        assertTrue(learner.onMidiMessage(byteArrayOf(0x80.toByte(), 72, 0)))
        assertTrue(learner.onMidiMessage(byteArrayOf(0x90.toByte(), 48, 100)))

        assertEquals(RangeLearnPhase.COMPLETE, learner.state.phase)
        assertEquals(2, learner.state.zoneId)
        assertEquals(48, learner.state.lowNote)
        assertEquals(72, learner.state.highNote)
        assertTrue(states.isNotEmpty())
    }

    @Test
    fun `range learner ignores controllers and releases when inactive`() {
        val learner = KeyboardRangeLearner()

        assertTrue(!learner.onMidiMessage(byteArrayOf(0x90.toByte(), 60, 100)))
        learner.begin(1)
        assertTrue(!learner.onMidiMessage(byteArrayOf(0xB0.toByte(), 1, 64)))
        learner.cancel()
        assertTrue(!learner.onMidiMessage(byteArrayOf(0x80.toByte(), 60, 0)))
    }

    @Test
    fun `three way template covers the PC1X keybed without gaps`() {
        val zones = ZoneTemplates.threeWaySplit().filter { it.enabled }
        val covered = (21..108).filter { note -> zones.any { note in it.lowNote..it.highNote } }

        assertEquals((21..108).toList(), covered)
        assertEquals(listOf("A0", "C3", "C6"), zones.map { midiNoteName(it.lowNote) })
    }

    @Test
    fun `zone router applies ranges layers channels and transpose`() {
        val sent = mutableListOf<ByteArray>()
        val router = KeyboardZoneRouter(send = { bytes -> sent += bytes; Result.success(Unit) })
        val zones = listOf(
            KeyboardZone(1, "MAIN", true, 48, 84, 0, 2, program = 0),
            KeyboardZone(2, "LAYER", true, 60, 84, 12, 3, program = 64),
        )
        router.start(zones)
        sent.clear()

        router.onMidiMessage(byteArrayOf(0x90.toByte(), 60, 100))
        router.onMidiMessage(byteArrayOf(0x80.toByte(), 60, 0))

        assertTrue(sent.any { it.contentEquals(byteArrayOf(0x91.toByte(), 60, 100)) })
        assertTrue(sent.any { it.contentEquals(byteArrayOf(0x92.toByte(), 72, 100)) })
        assertTrue(sent.any { it.contentEquals(byteArrayOf(0x81.toByte(), 60, 0)) })
        assertTrue(sent.any { it.contentEquals(byteArrayOf(0x82.toByte(), 72, 0)) })
    }

    @Test
    fun `arp left template separates arpeggiated left hand from direct right hand`() {
        val zones = ZoneTemplates.arpLeftLeadRight()
        val arp = zones.first { it.mode == ZoneMode.ARPEGGIATOR }
        val direct = zones.first { it.enabled && it.mode == ZoneMode.DIRECT }

        assertEquals(21..47, arp.lowNote..arp.highNote)
        assertEquals(1, arp.channel)
        assertEquals(84, arp.program)
        assertEquals(48..108, direct.lowNote..direct.highNote)
        assertEquals(2, direct.channel)
        assertEquals(80, direct.program)
    }

    @Test
    fun `router sends left notes only to arpeggiator and right notes only to direct output`() {
        val direct = mutableListOf<ByteArray>()
        val arp = mutableListOf<ByteArray>()
        val router = KeyboardZoneRouter(
            send = { bytes -> direct += bytes; Result.success(Unit) },
            sendToArpeggiator = { bytes -> arp += bytes },
        )
        router.start(ZoneTemplates.arpLeftLeadRight())
        direct.clear()

        router.onMidiMessage(byteArrayOf(0x90.toByte(), 36, 96))
        router.onMidiMessage(byteArrayOf(0x90.toByte(), 60, 110))
        router.onMidiMessage(byteArrayOf(0x80.toByte(), 36, 0))
        router.onMidiMessage(byteArrayOf(0x80.toByte(), 60, 0))

        assertEquals(2, arp.size)
        assertTrue(arp[0].contentEquals(byteArrayOf(0x90.toByte(), 36, 96)))
        assertTrue(arp[1].contentEquals(byteArrayOf(0x80.toByte(), 36, 0)))
        assertEquals(2, direct.size)
        assertTrue(direct[0].contentEquals(byteArrayOf(0x91.toByte(), 60, 110)))
        assertTrue(direct[1].contentEquals(byteArrayOf(0x81.toByte(), 60, 0)))
    }
}
