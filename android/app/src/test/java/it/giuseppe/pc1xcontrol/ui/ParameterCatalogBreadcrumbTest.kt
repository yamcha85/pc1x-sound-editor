package it.giuseppe.pc1xcontrol.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ParameterCatalogBreadcrumbTest {
    @Test
    fun selectedCandidateShowsOnlyCatalogContextAndStableId() {
        val path = ParameterCatalogBreadcrumb.forCatalog(
            layer = 2,
            categoryFilter = "dsp",
            candidateId = "dsp_selector_candidate",
        )

        assertEquals("PROGRAM IDENTITY UNKNOWN  ›  LAYER 2", path.programAndLayer)
        assertEquals("ALGORITHM UNKNOWN  ›  BLOCK UNKNOWN", path.algorithmAndBlock)
        assertEquals("CATALOG CATEGORY: dsp", path.category)
        assertEquals("CANDIDATE ID: dsp_selector_candidate", path.candidate)
    }

    @Test
    fun allCategoryAndNoSelectionAreNotPresentedAsARealFamilyOrCandidate() {
        val path = ParameterCatalogBreadcrumb.forCatalog(1, "All", null)

        assertEquals("CATALOG CATEGORY FILTER: ALL", path.category)
        assertEquals("CANDIDATE NOT SELECTED", path.candidate)
        assertEquals("ALGORITHM UNKNOWN  ›  BLOCK UNKNOWN", path.algorithmAndBlock)
    }

    @Test
    fun blankCategoryAndCandidateStayExplicitlyUnselected() {
        val path = ParameterCatalogBreadcrumb.forCatalog(4, "  ", " ")

        assertEquals("CATALOG CATEGORY FILTER: ALL", path.category)
        assertEquals("CANDIDATE NOT SELECTED", path.candidate)
    }

    @Test
    fun invalidLayerIsRejected() {
        val result = runCatching { ParameterCatalogBreadcrumb.forCatalog(0, "filter", null) }

        assertTrue(result.isFailure)
    }
}
