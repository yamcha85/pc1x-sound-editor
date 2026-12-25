package it.giuseppe.pc1xcontrol.pc1x

internal enum class CatalogReportObservationStatus {
    RAW_OBSERVED,
    UNKNOWN,
    LAYER_ABSENT,
    FIELD_NOT_IN_REPORT,
    WIDTH_MISMATCH,
}

/** Raw value projected only through an exact stable ID from an already decoded report. */
internal data class CatalogReportObservation(
    val role: String,
    val parameterId: String,
    val reportVersion: String,
    val programName: String,
    val model: String,
    val os: String,
    val format: String,
    val inputSha256: String,
    val provenance: List<String>,
    val layerNumber: Int,
    val status: CatalogReportObservationStatus,
    val rawValue: Int?,
    val reason: String?,
    val rawEvidence: List<String>,
    val interpretationReason: String,
    val editingDomainReason: String,
    val evidenceNeeded: String,
    val references: List<InspectionReference>,
)

/** Connects validated report IDs to catalog candidates without offset or label inference. */
internal object ParameterCatalogReportAdapter {
    fun project(
        candidate: ParameterCandidate,
        layerNumber: Int,
        report: SoundInspectionReport?,
    ): List<CatalogReportObservation> {
        require(layerNumber in 1..4) { "invalid layer number" }
        if (report == null) return emptyList()

        val programs = buildList {
            add("Program A (primary report)" to report.program)
            report.other?.let { add("Program B (comparison report)" to it) }
        }
        val field = SoundInspectionField.entries.singleOrNull { it.id == candidate.id }
        return programs.map { (role, program) ->
            projectProgram(candidate, layerNumber, report.version, role, program, field)
        }
    }

    private fun projectProgram(
        candidate: ParameterCandidate,
        layerNumber: Int,
        version: InspectionVersion,
        role: String,
        program: InspectionProgram,
        field: SoundInspectionField?,
    ): CatalogReportObservation {
        fun result(
            status: CatalogReportObservationStatus,
            rawValue: Int? = null,
            reason: String? = null,
            rawEvidence: List<String> = emptyList(),
            interpretationReason: String = "UNKNOWN",
            editingDomainReason: String = candidate.missingProof,
            evidenceNeeded: String = field?.comparisonEvidenceNeeded
                ?: "A report with this exact candidate ID and supported context is required.",
            references: List<InspectionReference> = emptyList(),
        ) = CatalogReportObservation(
            role = role,
            parameterId = candidate.id,
            reportVersion = version.wire,
            programName = program.name,
            model = program.model,
            os = program.os,
            format = program.format,
            inputSha256 = program.inputSha256,
            provenance = program.provenance.toList(),
            layerNumber = layerNumber,
            status = status,
            rawValue = rawValue,
            reason = reason,
            rawEvidence = rawEvidence.toList(),
            interpretationReason = interpretationReason,
            editingDomainReason = editingDomainReason,
            evidenceNeeded = evidenceNeeded,
            references = references.toList(),
        )

        if (field == null) {
            return result(
                CatalogReportObservationStatus.FIELD_NOT_IN_REPORT,
                reason = "No exact field ID in the report model; label and offset fallbacks are disabled.",
            )
        }
        if (!SoundInspectionDecoder.supportsField(version, field)) {
            return result(
                CatalogReportObservationStatus.FIELD_NOT_IN_REPORT,
                reason = "This report version does not define the exact field ID.",
            )
        }
        if (field.width != candidate.width || candidate.width !in 1..2) {
            return result(
                CatalogReportObservationStatus.WIDTH_MISMATCH,
                reason = "Catalog and report field widths do not match.",
            )
        }
        val layer = program.layers.singleOrNull { it.number == layerNumber }
            ?: return result(
                CatalogReportObservationStatus.LAYER_ABSENT,
                reason = "Layer $layerNumber is absent from this report.",
            )
        val raw = layer.fields[field]
            ?: return result(
                CatalogReportObservationStatus.FIELD_NOT_IN_REPORT,
                reason = "This report version has no value for the exact field ID.",
            )
        val details = layer.details[field]
        if (raw.value == null) {
            return result(
                CatalogReportObservationStatus.UNKNOWN,
                reason = raw.reason ?: "Raw value is UNKNOWN in the report.",
                rawEvidence = raw.evidence,
                interpretationReason = details?.interpretationReason ?: "UNKNOWN",
                editingDomainReason = details?.editingDomainReason ?: candidate.missingProof,
                evidenceNeeded = details?.evidenceNeeded ?: field.comparisonEvidenceNeeded,
                references = details?.references.orEmpty(),
            )
        }
        val max = if (candidate.width == 1) 0xff else 0xffff
        if (raw.value !in 0..max) {
            return result(
                CatalogReportObservationStatus.WIDTH_MISMATCH,
                reason = "Report raw value is outside the candidate width.",
            )
        }
        return result(
            CatalogReportObservationStatus.RAW_OBSERVED,
            rawValue = raw.value,
            rawEvidence = raw.evidence,
            interpretationReason = details?.interpretationReason ?: "UNKNOWN",
            editingDomainReason = details?.editingDomainReason ?: candidate.missingProof,
            evidenceNeeded = details?.evidenceNeeded ?: field.comparisonEvidenceNeeded,
            references = details?.references.orEmpty(),
        )
    }
}
