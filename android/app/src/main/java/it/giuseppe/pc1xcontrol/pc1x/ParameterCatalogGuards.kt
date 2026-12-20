package it.giuseppe.pc1xcontrol.pc1x

import org.json.JSONArray
import org.json.JSONObject

/**
 * Fail-closed guards for the read-only PC1X candidate catalog
 * (`parameter_catalog.json`), extracted from the catalog parser so the exact
 * type and no-write rules can be reviewed and reused independently of any UI.
 *
 * These guards never promote a candidate to writable, never accept a fabricated
 * value and never map parameter IDs. They only reject unsafe catalog metadata.
 */
internal object ParameterCatalogGuards {
    /** Registry counters must be exact integers and consistent with the parameter array. */
    fun checkRegistry(registry: JSONObject, parameters: JSONArray) {
        require(registry.opt("candidate_count") is Int && registry.opt("candidate_count") == parameters.length() &&
            registry.opt("writable_count") is Int && registry.opt("writable_count") == 0)
    }

    /** Every candidate must stay scoped to a layer, read-only and fully unverified on write. */
    fun checkCandidateAccess(parameter: JSONObject) {
        val access = parameter.getJSONObject("access")
        require(access.opt("mode") == "candidate_read_only" && access.opt("can_stage_edit") == false &&
            access.opt("can_export_installable") == false && access.opt("can_transmit") == false)
        require(parameter.opt("scope") == "layer")
        val constraints = parameter.getJSONObject("value_constraints")
        for (name in listOf("valid_write_range", "enum_verified_pc1x", "units_verified_pc1x")) {
            require(constraints.has(name) && constraints.isNull(name)) { "Unsupported verified constraint: $name" }
        }
    }

    /** Documentary controls must remain non-editable and must not carry fabricated offsets or values. */
    fun checkDocumentaryControl(control: JSONObject) {
        require(control.opt("editable") == false && control.opt("writeAuthorized") == false &&
            control.opt("deviceReadVerified") == false && control.has("binaryOffset") && control.isNull("binaryOffset") &&
            control.has("currentValue") && control.isNull("currentValue"))
    }
}
