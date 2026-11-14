package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

class ResearchProgramCodecTest {
    @Test fun readsExistingLocalProgramWithoutModifyingIt() {
        val original = privateFixture("solar-user001-original.syx")
        val before = original.copyOf()
        val decoded = ResearchProgramCodec.frame(original)
        assertEquals(4, decoded.layers.size)
        assertTrue(decoded.checksumValidated)
        assertEquals(473, decoded.layers.first().fields.first().absoluteOffset)
        assertArrayEquals(before, original)
    }
    @Test fun summaryClearlyReportsEvidenceAndRejectsInvalidFrames() {
        val lines = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
            .bufferedReader().use { it.readLines() }
        val frame = lines.first { it.startsWith("frame4\t") }.split('\t')[3]
            .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        val summary = ResearchProgramCodec.describeFrame(frame)
        assertTrue(summary.contains("4 layer(s)"))
        assertTrue(summary.contains("1169 / +183: 05"))
        assertTrue(summary.contains("PC1X_ALIGNMENT_CANDIDATE"))
        assertTrue(summary.contains("bit 0x04 remains unknown"))
        assertTrue(ResearchProgramCodec.describeFrame(byteArrayOf(1)).contains("unsupported or invalid"))
    }
    @Test fun sharedSyntheticVectors() {
        val stream = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
        stream.bufferedReader().useLines { lines -> lines.forEach { line ->
            val (name, mode, expected, hex) = line.split('\t')
            val bytes = hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
            val before = bytes.copyOf()
            val result = runCatching { if (mode == "frame") ResearchProgramCodec.frame(bytes) else ResearchProgramCodec.body(bytes) }
            assertArrayEquals("input mutated: $name", before, bytes)
            if (expected == "error") assertTrue("expected rejection: $name", result.isFailure)
            else {
                val value = result.getOrThrow()
                assertEquals(name, expected.toInt(), value.layers.size)
                assertEquals(mode == "frame", value.checksumValidated)
                value.layers.forEachIndexed { i, layer ->
                    assertEquals(listOf(2+i, 127, i, 254), layer.fields.map { it.value })
                    assertEquals(listOf(183,199,226,227).map { 290 + i*232 + it }, layer.fields.map { it.absoluteOffset })
                    assertTrue(layer.fields.all { it.evidence == "PC1X_ALIGNMENT_CANDIDATE" })
                }
            }
        } }
    }
}
