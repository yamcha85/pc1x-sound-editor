package it.giuseppe.pc1xcontrol.pc1x

import java.io.File
import java.security.MessageDigest
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test

class ParameterCatalogReportAdapterTest {
    private val catalog = ParameterCatalog.parse(
        File("src/main/assets/parameter_catalog.json").readText(Charsets.UTF_8),
    )

    private fun candidate(id: String) = catalog.candidates.single { it.id == id }

    private fun layer(
        number: Int,
        fields: Map<SoundInspectionField, InspectionValue<Int>>,
        details: Map<SoundInspectionField, InspectionFieldDetails> = emptyMap(),
    ) = InspectionLayer(
        number = number,
        fields = fields,
        lfo = InspectionValue(null, "compiler prediction not part of this test"),
        funSelectors = InspectionValue(null, "compiler prediction not part of this test"),
        instruction = InspectionValue(null, "instruction not part of this test"),
        details = details,
    )

    private fun program(
        name: String,
        layers: List<InspectionLayer>,
        model: String = "Kurzweil PC1X",
        os: String = "1.01",
        format: String = "pinned_pc1_os101_primary_compact",
        inputSha256: String = "a".repeat(64),
    ) = InspectionProgram(
        name, model, os, format, inputSha256, listOf("Synthetic report provenance"), layers,
    )

    private fun report(
        primary: InspectionProgram,
        other: InspectionProgram? = null,
        version: InspectionVersion = InspectionVersion.V2,
    ) = SoundInspectionReport(version, primary, other, emptyList())

    @Test fun projectsOnlyExactIdAndWidthAndPreservesReportContext() {
        val details = InspectionFieldDetails(
            origin = "raw field from report",
            interpretationReason = "No PC1X semantic interpretation verified.",
            editingDomainReason = "Legal write values are not established.",
            evidenceNeeded = "Verify same-layer consumer and controlled effect.",
            references = listOf(
                InspectionReference(InspectionReferenceClass.RAW, "PC1X-164", "Firmware-derived profile only"),
            ),
        )
        val source = program(
            "Solar Lead",
            listOf(
                layer(
                    1,
                    mapOf(SoundInspectionField.LFO_PHASE to InspectionValue(42, null, listOf("raw byte observation"))),
                    mapOf(SoundInspectionField.LFO_PHASE to details),
                ),
            ),
            inputSha256 = "b".repeat(64),
        )
        val projection = ParameterCatalogReportAdapter.project(
            candidate("lfo1_phase_candidate"), 1, report(source),
        ).single()

        assertEquals(CatalogReportObservationStatus.RAW_OBSERVED, projection.status)
        assertEquals("lfo1_phase_candidate", projection.parameterId)
        assertEquals(42, projection.rawValue)
        assertEquals("Solar Lead", projection.programName)
        assertEquals("Kurzweil PC1X", projection.model)
        assertEquals("1.01", projection.os)
        assertEquals("pinned_pc1_os101_primary_compact", projection.format)
        assertEquals("b".repeat(64), projection.inputSha256)
        assertEquals(InspectionVersion.V2.wire, projection.reportVersion)
        assertEquals(details.interpretationReason, projection.interpretationReason)
        assertEquals(details.editingDomainReason, projection.editingDomainReason)
        assertEquals(details.evidenceNeeded, projection.evidenceNeeded)
        assertEquals(InspectionReferenceClass.RAW, projection.references.single().type)

        val widthMismatch = ParameterCatalogReportAdapter.project(
            candidate("lfo1_phase_candidate").copy(width = 2), 1, report(source),
        ).single()
        assertEquals(CatalogReportObservationStatus.WIDTH_MISMATCH, widthMismatch.status)
        assertNull(widthMismatch.rawValue)
    }

    @Test fun unknownAndAbsentValuesStayUnknownWithoutFallback() {
        val unknownReport = report(
            program(
                "Unknown context",
                listOf(
                    layer(
                        1,
                        mapOf(SoundInspectionField.LFO_PHASE to InspectionValue(null, "segment not present")),
                    ),
                ),
                model = "UNKNOWN",
                os = "UNKNOWN",
                format = "observed_form1_expanded_290_232",
            ),
            version = InspectionVersion.V1,
        )
        val unknown = ParameterCatalogReportAdapter.project(
            candidate("lfo1_phase_candidate"), 1, unknownReport,
        ).single()
        assertEquals(CatalogReportObservationStatus.UNKNOWN, unknown.status)
        assertNull(unknown.rawValue)
        assertEquals("segment not present", unknown.reason)
        assertEquals("UNKNOWN", unknown.model)
        assertEquals("UNKNOWN", unknown.os)

        val absentLayer = ParameterCatalogReportAdapter.project(
            candidate("lfo1_phase_candidate"), 2, unknownReport,
        ).single()
        assertEquals(CatalogReportObservationStatus.LAYER_ABSENT, absentLayer.status)
        assertNull(absentLayer.rawValue)

        val candidateWithoutExactReportId = catalog.candidates.first { item ->
            SoundInspectionField.entries.none { it.id == item.id }
        }
        val noFallback = ParameterCatalogReportAdapter.project(
            candidateWithoutExactReportId, 1, unknownReport,
        ).single()
        assertEquals(CatalogReportObservationStatus.FIELD_NOT_IN_REPORT, noFallback.status)
        assertNull(noFallback.rawValue)
        assertTrue(noFallback.reason!!.contains("exact field ID"))
    }

    @Test fun comparisonProgramsRemainSeparateAndVersionGapsAreExplicit() {
        val primary = program(
            "Program A",
            listOf(layer(1, mapOf(SoundInspectionField.LFO_PHASE to InspectionValue(10, null)))),
        )
        val other = program(
            "Program B",
            listOf(layer(1, mapOf(SoundInspectionField.LFO_PHASE to InspectionValue(20, null)))),
            inputSha256 = "c".repeat(64),
        )
        val pair = ParameterCatalogReportAdapter.project(
            candidate("lfo1_phase_candidate"), 1, report(primary, other),
        )
        assertEquals(2, pair.size)
        assertEquals("Program A (primary report)", pair[0].role)
        assertEquals(10, pair[0].rawValue)
        assertEquals("Program B (comparison report)", pair[1].role)
        assertEquals(20, pair[1].rawValue)
        assertNotEquals(pair[0].inputSha256, pair[1].inputSha256)

        val envelopeCandidate = candidate("ampenv_natural_flag_candidate")
        val oldVersion = ParameterCatalogReportAdapter.project(
            envelopeCandidate, 1, report(primary, version = InspectionVersion.V1),
        ).single()
        assertEquals(CatalogReportObservationStatus.FIELD_NOT_IN_REPORT, oldVersion.status)
        assertNull(oldVersion.rawValue)
        assertTrue(ParameterCatalogReportAdapter.project(envelopeCandidate, 1, null).isEmpty())
        assertTrue(runCatching {
            ParameterCatalogReportAdapter.project(envelopeCandidate, 0, report(primary))
        }.isFailure)
    }

    @Test fun localPc1x164PinnedOs101ReportsMapAllElevenLayersWhenProvided() {
        val directory = System.getenv("PC1X_LOCAL_REPORT_DIR")
        assumeTrue("Set PC1X_LOCAL_REPORT_DIR for the local-only PC1X-164 evidence test.", !directory.isNullOrBlank())
        val cases = listOf(
            Triple("Solar-Lead.json", "Solar Lead", 4) to
                "db760861f98fd6badbfd909c1a576e5f81805921c39c6339d4671fe2159cc754",
            Triple("Piano-and-Strings.json", "Piano & Strings", 4) to
                "cc11ade984b96f80c46fa2b57191449f14ab73cca12b60aff1b05b83b306f069",
            Triple("Warm-Grand.json", "Warm Grand", 3) to
                "01524b61e7f7469acb6070a636f96d69b80e8a6dfbc74ecaa6a1d9947b1e6e55",
        )
        val os101ImageSha256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
        val ids = listOf(
            "lfo1_phase_candidate",
            "lfo1_shape_candidate",
            "fun1_function_candidate",
            "fun1_input_a_candidate",
            "fun1_input_b_candidate",
        )
        var layerTotal = 0
        for ((case, expectedFileSha) in cases) {
            val (filename, name, expectedLayers) = case
            val file = File(directory!!, filename)
            assertTrue("PC1X-164 report missing: $filename", file.isFile)
            val bytes = file.readBytes()
            assertEquals(
                expectedFileSha,
                MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) },
            )
            val decoded = SoundInspectionDecoder.decode(bytes)
            assertEquals(InspectionVersion.V2, decoded.version)
            assertNull(decoded.other)
            assertEquals(name, decoded.program.name)
            assertEquals("Kurzweil PC1X", decoded.program.model)
            assertEquals("1.01", decoded.program.os)
            assertEquals("pinned_pc1_os101_primary_compact", decoded.program.format)
            assertEquals(os101ImageSha256, decoded.program.inputSha256)
            assertEquals(expectedLayers, decoded.program.layers.size)
            assertTrue(decoded.program.provenance.any { it.contains("pinned OS 1.01 image") })
            for (layer in decoded.program.layers) {
                for (id in ids) {
                    val projection = ParameterCatalogReportAdapter.project(candidate(id), layer.number, decoded).single()
                    assertEquals(CatalogReportObservationStatus.RAW_OBSERVED, projection.status)
                    assertNotNull(projection.rawValue)
                    assertEquals(name, projection.programName)
                    assertEquals(os101ImageSha256, projection.inputSha256)
                }
            }
            layerTotal += decoded.program.layers.size
        }
        assertEquals(11, layerTotal)
    }
}
