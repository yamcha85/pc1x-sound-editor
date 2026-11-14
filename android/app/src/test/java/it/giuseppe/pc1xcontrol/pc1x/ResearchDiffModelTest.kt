package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.IOException
import java.io.InputStream

class ResearchDiffModelTest {
    private fun fixture(name: String) = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
        .bufferedReader().useLines { lines -> lines.first { it.startsWith("$name\t") }.split('\t')[3].chunked(2).map { it.toInt(16).toByte() }.toByteArray() }

    private fun changedFrame(original: ByteArray): ByteArray {
        val result = original.copyOf()
        val start = (13 until result.size).first { result[it] == 0.toByte() } + 2
        result[start] = (result[start].toInt() xor 1).toByte()
        result[result.lastIndex - 1] = (result.sliceArray(start until result.lastIndex - 1).sumOf { it.toInt() and 127 } and 127).toByte()
        return result
    }

    @Test fun selectionComparisonAndClearAreInMemory() {
        val model = ResearchDiffModel(); val a = fixture("frame4"); val b = changedFrame(a)
        val aCopy = a.copyOf(); val bCopy = b.copyOf()
        model.select(ResearchDiffModel.Side.A, a); model.select(ResearchDiffModel.Side.B, b)
        val state = model.compare()
        assertNull(state.error); assertEquals("Synthetic", state.report!!.programName)
        assertEquals(4, state.report!!.layers); assertFalse(state.report!!.differences.isEmpty())
        assertEquals(12, state.a!!.hash.length)
        assertArrayEquals(aCopy, a); assertArrayEquals(bCopy, b)
        a[0] = 0; b[0] = 0
        assertNotNull(model.compare().report) // model owns copies
        assertEquals(ResearchDiffModel.State(), model.clear())
        assertNull(model.compare().report)
    }

    @Test fun distinguishFailuresAndDoNotKeepStaleSelection() {
        val model = ResearchDiffModel(); val a = fixture("frame1")
        model.select(ResearchDiffModel.Side.A, a); model.select(ResearchDiffModel.Side.B, a.copyOf())
        assertTrue(model.compare().report!!.differences.isEmpty())
        val bad = model.select(ResearchDiffModel.Side.B, fixture("checksum"))
        assertTrue(bad.error!!.contains("checksum", ignoreCase = true)); assertNull(bad.b); assertNull(bad.report)
        model.select(ResearchDiffModel.Side.B, fixture("frame4"))
        assertTrue(model.compare().error!!.contains("sizes"))
        val changedName = a.copyOf(); changedName[13] = 'X'.code.toByte()
        model.select(ResearchDiffModel.Side.B, changedName)
        assertTrue(model.compare().error!!.contains("headers"))
        assertTrue(model.select(ResearchDiffModel.Side.B, fixture("truncated")).error!!.contains("invalid"))
        assertTrue(model.select(ResearchDiffModel.Side.B, ByteArray(1501)).error!!.contains("1500"))
    }

    @Test fun boundedReaderRejectsOversizeAndPropagatesReadError() {
        assertEquals(1500, ResearchDiffModel.readBounded(ByteArrayInputStream(ByteArray(1500))).size)
        try { ResearchDiffModel.readBounded(ByteArrayInputStream(ByteArray(1501))); fail("oversize accepted") } catch (_: IllegalArgumentException) { }
        try { ResearchDiffModel.readBounded(object : InputStream() { override fun read(): Int = throw IOException() }); fail("IO error swallowed") } catch (_: IOException) { }
    }
}
