package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.IOException
import java.io.InputStream

class ResearchProgramImportTest {
    @Test fun sharedFramesAndInvalidFixtures() {
        val stream = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
        stream.bufferedReader().useLines { lines -> lines.forEach { line ->
            val (name, mode, expected, hex) = line.split('\t')
            val bytes = hex.chunked(2).map { it.toInt(16).toByte() }.toByteArray()
            val before = bytes.copyOf()
            val result = ResearchProgramImport.parse(bytes)
            if (mode == "frame" && expected != "error") {
                assertTrue(name, result is ResearchProgramImport.Result.Success)
                assertEquals(expected.toInt(), (result as ResearchProgramImport.Result.Success).program.layers.size)
                assertTrue(result.program.checksumValidated)
            } else assertTrue(name, result is ResearchProgramImport.Result.Error)
            assertArrayEquals(before, bytes)
        } }
    }

    @Test fun limitsSizeBeforeParsingAndHandlesFailures() {
        val tooLong = ByteArray(ResearchProgramImport.MAX_BYTES + 1)
        assertTrue(ResearchProgramImport.read(ByteArrayInputStream(tooLong)) is ResearchProgramImport.Result.Error)
        assertTrue(ResearchProgramImport.parse(tooLong) is ResearchProgramImport.Result.Error)
        val errorStream = object : InputStream() { override fun read(): Int = throw IOException("test") }
        assertTrue(ResearchProgramImport.read(errorStream) is ResearchProgramImport.Result.Error)
        val denied = object : InputStream() { override fun read(): Int = throw SecurityException("test") }
        assertTrue(ResearchProgramImport.read(denied) is ResearchProgramImport.Result.Error)
    }

    @Test fun rejectsNonAsciiNameWithValidPayload() {
        val line = javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
            .bufferedReader().useLines { it.first { line -> line.startsWith("frame1\t") } }
        val bytes = line.split('\t')[3].chunked(2).map { it.toInt(16).toByte() }.toByteArray()
        bytes[13] = 0x1f
        assertTrue(ResearchProgramImport.parse(bytes) is ResearchProgramImport.Result.Error)
    }
}
