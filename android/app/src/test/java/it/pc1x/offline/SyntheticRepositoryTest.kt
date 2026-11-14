package it.pc1x.offline

import org.junit.Assert.*
import org.junit.Test

class SyntheticRepositoryTest {
    @Test fun fixtureToCodecToViewerState() {
        val state = SyntheticRepository().load()
        assertNull(state.error)
        assertEquals(listOf(1, 4), state.programs.map { it.layers.size })
        val layer = state.programs[1].layers[3]
        assertEquals(listOf("7F", "1B", "00", "FE"), layer.fields.map { it.rawHex })
        assertEquals(1169, layer.baseOffset + layer.fields.first().offset)
        assertTrue(layer.fields.all { it.sample == null && it.tier == "PC1X_ALIGNMENT_CANDIDATE" })
    }
    @Test fun corruptInputProducesErrorWithoutPartialPrograms() {
        val source = byteArrayOf(1, 2, 3)
        val result = SyntheticRepository().decode(listOf(source))
        assertTrue(result.error!!.contains("could not be decoded"))
        assertTrue(result.programs.isEmpty())
        assertArrayEquals(byteArrayOf(1, 2, 3), source)
    }
}
