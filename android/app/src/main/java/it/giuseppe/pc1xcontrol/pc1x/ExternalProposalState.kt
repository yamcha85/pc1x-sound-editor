package it.giuseppe.pc1xcontrol.pc1x

/** Replacing or clearing the reference frame invalidates every preview derived from it. */
internal data class ExternalProposalState(
    val snapshot: ExternalPatchPreview.Snapshot? = null,
    val patchReport: ExternalPatchPreview.Report? = null,
    val recipeReport: SoundRecipePreview.Report? = null,
) {
    fun withSnapshot(value: ExternalPatchPreview.Snapshot?): ExternalProposalState =
        copy(snapshot = value, patchReport = null, recipeReport = null)

    fun clearPreviews(): ExternalProposalState =
        copy(patchReport = null, recipeReport = null)
}
