package it.pc1x.offline

import org.junit.Assert.*
import org.junit.Test

class CodecTest {
    @Test fun sharedSyntheticVectors() {
        val stream = javaClass.classLoader!!.getResourceAsStream("codec-vectors.tsv")!!
        stream.bufferedReader().useLines { lines -> lines.forEach { line ->
            val (name, mode, expected, hex) = line.split('\t')
            val bytes = hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
            val before = bytes.copyOf()
            val result = runCatching { if (mode == "frame") ReadOnlyCodec.frame(bytes) else ReadOnlyCodec.body(bytes) }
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
