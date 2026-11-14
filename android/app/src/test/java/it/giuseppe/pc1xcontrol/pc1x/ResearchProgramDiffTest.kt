package it.giuseppe.pc1xcontrol.pc1x

import org.junit.Assert.*
import org.junit.Test

/** Synthetic-only JVM tests. No private fixtures or connected instruments. */
class ResearchProgramDiffTest {
    private fun fixture(name: String): ByteArray =
        javaClass.classLoader!!.getResourceAsStream("research-codec-vectors.tsv")!!
            .bufferedReader().useLines { lines ->
                lines.first { it.startsWith("$name\t") }.split('\t')[3]
                    .chunked(2).map { it.toInt(16).toByte() }.toByteArray()
            }

    private fun altered(original: ByteArray, changes: Map<Int, Int>): ByteArray {
        val parsed = ResearchProgramCodec.parseObservedFrame(original)
        val body = parsed.decodedBody.copyOf()
        for ((index, value) in changes) {
            require(index in body.indices && value in 0..255)
            body[index] = value.toByte()
        }
        val packed = ArrayList<Byte>()
        var acc = 0
        var bits = 0
        for (byte in body) {
            acc = (acc shl 8) or (byte.toInt() and 255)
            bits += 8
            while (bits >= 7) {
                bits -= 7
                packed.add(((acc shr bits) and 127).toByte())
                acc = acc and ((1 shl bits) - 1)
            }
        }
        if (bits > 0) packed.add(((acc shl (7 - bits)) and 127).toByte())
        val checksum = (packed.sumOf { it.toInt() and 127 } and 127).toByte()
        val result = parsed.prefix + packed.toByteArray() + byteArrayOf(checksum, 0xF7.toByte())
        assertEquals(original.size, result.size)
        assertTrue(ResearchProgramCodec.frame(result).checksumValidated)
        return result
    }

    @Test fun reportsBodyAndLayerDiffsWithoutMutatingInput() {
        val before = fixture("frame4")
        val copy = before.copyOf()
        val after = altered(before, mapOf(10 to 9, 453 to 177, 474 to 244, 749 to 3))
        val afterCopy = after.copyOf()
        val report = ResearchProgramDiff.compare(before, after)
        assertEquals("Synthetic", report.programName)
        assertEquals(1218, report.bodyBytes)
        assertEquals(4, report.layers)
        assertEquals(listOf(10, 453, 474, 749), report.differences.map { it.bodyOffset })
        assertEquals(listOf<Int?>(null, 1, 1, 2), report.differences.map { it.layer })
        assertEquals(listOf<Int?>(null, 163, 184, 227), report.differences.map { it.layerRelativeOffset })
        assertEquals(listOf(9, 177, 244, 3), report.differences.map { it.after })
        assertEquals(64, report.originalSha256.length)
        assertNotEquals(report.originalSha256, report.candidateSha256)
        assertFalse(report.soundValidatedOnPc1x)
        assertFalse(report.editingAuthorized)
        assertTrue(report.differences.all { it.evidence == "RAW_DIFFERENCE_ONLY" })
        assertArrayEquals(copy, before)
        assertArrayEquals(afterCopy, after)
    }

    @Test fun acceptsIdenticalCopiesForAllFourLayerCounts() {
        for (count in 1..4) {
            val bytes = fixture("frame$count")
            val result = ResearchProgramDiff.compare(bytes, bytes.copyOf())
            assertEquals(count, result.layers)
            assertTrue(result.differences.isEmpty())
            assertEquals(result.originalSha256, result.candidateSha256)
        }
    }

    @Test fun rejectsMismatchedHeaderBodySizeOrChecksum() {
        val original = fixture("frame1")
        val changedName = original.copyOf()
        changedName[13] = 'X'.code.toByte()
        assertTrue(ResearchProgramCodec.frame(changedName).checksumValidated)
        assertTrue(runCatching { ResearchProgramDiff.compare(original, changedName) }.isFailure)
        assertTrue(runCatching { ResearchProgramDiff.compare(original, fixture("frame4")) }.isFailure)
        val broken = original.copyOf()
        broken[broken.lastIndex - 1] = ((broken[broken.lastIndex - 1].toInt() + 1) and 127).toByte()
        assertTrue(runCatching { ResearchProgramDiff.compare(original, broken) }.isFailure)
    }
}
