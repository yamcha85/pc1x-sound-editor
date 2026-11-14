package it.pc1x.offline

import org.junit.Assert.*
import org.junit.Test

class ModelTest {
    @Test fun sampleLayoutsAndOffsets() {
        assertEquals(1, syntheticProgram(1).layers.size)
        val p = syntheticProgram(4)
        assertEquals(4, p.layers.size)
        assertEquals(986, p.layers[3].baseOffset)
        assertEquals(1169, p.layers[3].baseOffset + p.layers[3].fields[0].offset)
    }
    @Test fun samplesAndUnknownsRemainDistinct() {
        assertEquals("02", field(183, 2).rawHex)
        assertEquals("2POLE LOWPASS", field(183, 2).sample)
        assertNull(field(183, 0x7f).sample)
        assertNull(field(199, 0x1b).sample)
        assertEquals("12 dB", field(226, 2).sample)
        assertNull(field(226, 3).sample)
        assertNull(field(227, 4).sample)
    }
    @Test(expected = IllegalArgumentException::class) fun invalidLayerCount() { syntheticProgram(2) }
    @Test(expected = IllegalArgumentException::class) fun invalidRaw() { field(226, 256) }
}
