package it.giuseppe.pc1xcontrol.ui

/**
 * Truthful navigation labels for the read-only candidate catalog.
 *
 * Only the selected layer, catalog category filter and stable catalog ID are
 * known here. Program identity, sound algorithm and DSP block stay UNKNOWN.
 */
internal data class ParameterCatalogBreadcrumb(
    val programAndLayer: String,
    val algorithmAndBlock: String,
    val category: String,
    val candidate: String,
) {
    companion object {
        fun forCatalog(layer: Int, categoryFilter: String, candidateId: String?): ParameterCatalogBreadcrumb {
            require(layer > 0) { "Layer must be positive" }
            val category = categoryFilter.trim()
            val selectedId = candidateId?.trim()?.takeIf { it.isNotEmpty() }
            return ParameterCatalogBreadcrumb(
                programAndLayer = "PROGRAM IDENTITY UNKNOWN  ›  LAYER $layer",
                algorithmAndBlock = "ALGORITHM UNKNOWN  ›  BLOCK UNKNOWN",
                category = if (category.isBlank() || category == "All") {
                    "CATALOG CATEGORY FILTER: ALL"
                } else {
                    "CATALOG CATEGORY: $category"
                },
                candidate = selectedId?.let { "CANDIDATE ID: $it" } ?: "CANDIDATE NOT SELECTED",
            )
        }
    }
}
