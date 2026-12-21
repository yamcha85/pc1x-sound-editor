package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import org.junit.Assert.*
import org.junit.Test

/** Synthetic-only projection tests. No private Program fixture or device is used. */
class ImportedCandidateRawValuesTest {
    private fun fixture(name: String): ByteArray =
        javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
            .bufferedReader().useLines { lines ->
                lines.first { it.startsWith("$name\t") }.split('\t')[3]
                    .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
            }

    private fun catalog(): ParameterCatalog =
        ParameterCatalog.parse(File("src/main/assets/parameter_catalog.json").readText(Charsets.UTF_8))

    @Test fun projectsOnlyDeclaredRawBytesForAllCatalogFieldsAndLayers() {
        val input = fixture("frame4")
        val before = input.copyOf()
        val body = ResearchProgramCodec.parseObservedFrame(input).decodedBody
        val session = OfflineEditSession.open(input)
        val catalog = catalog()

        assertEquals(56, catalog.candidates.size)
        for (layer in 1..4) {
            for (candidate in catalog.candidates) {
                val projected = session.candidateRawBytes(candidate, layer)
                assertNotNull("${candidate.id} layer $layer", projected)
                val value = projected!!
                val expectedOffsets = (0 until candidate.width).map {
                    290 + (layer - 1) * 232 + candidate.relativeOffset + it
                }
                assertEquals(candidate.id, expectedOffsets, value.bodyOffsets)
                assertEquals(candidate.id, expectedOffsets.map { body[it].toInt() and 0xff }, value.bytes)
                assertEquals(candidate.id, candidate.width, value.bytes.size)
            }
        }

        val oneByte = catalog.candidates.first { it.width == 1 }
        val twoBytes = catalog.candidates.first { it.width == 2 }
        assertEquals(1, session.candidateRawBytes(oneByte, 1)!!.bytes.size)
        assertEquals(2, session.candidateRawBytes(twoBytes, 1)!!.bytes.size)
        assertArrayEquals("inspection must not mutate the source frame", before, input)
        assertTrue(session.compare().differences.isEmpty())
    }

    @Test fun unavailableLayersAndInconsistentCandidateCoordinatesFailClosed() {
        val fourLayer = OfflineEditSession.open(fixture("frame4"))
        val oneLayer = OfflineEditSession.open(fixture("frame1"))
        val catalog = catalog()
        val candidate = catalog.candidates.first { it.width == 1 }

        assertNull(oneLayer.candidateRawBytes(candidate, 2))
        val wrongOffset = candidate.copy(
            offsets = candidate.offsets.mapIndexed { index, offsets ->
                if (index == 0) offsets.mapIndexed { position, offset ->
                    if (position == 0) offset + 1 else offset
                } else offsets
            },
        )
        assertNull(fourLayer.candidateRawBytes(wrongOffset, 1))
        val wrongWidth = candidate.copy(width = 2)
        assertNull(fourLayer.candidateRawBytes(wrongWidth, 1))
    }

    @Test fun invalidImportedFrameCannotProduceAReadOnlySession() {
        val invalid = fixture("frame1")
        invalid[invalid.lastIndex - 1] = ((invalid[invalid.lastIndex - 1].toInt() + 1) and 0x7f).toByte()
        assertTrue(ResearchProgramImport.parse(invalid) is ResearchProgramImport.Result.Error)
    }
}
