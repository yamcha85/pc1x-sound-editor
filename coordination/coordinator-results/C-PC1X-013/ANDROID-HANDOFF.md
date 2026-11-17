# C-PC1X-013 — Android read-only handoff (2026-11-17)

Scope: coordinator contract only; implementation belongs to Codex PC1X-036. No MIDI, SysEx, Android device or hardware test was performed.

## Input and invocation
- Canonical input: `schemas/pc1x-layer-field-atlas-v0.14.json` plus `evidence/pc1x-edit-allowlist-matrix-v0.14.json`.
- Build 56 view records using `tools/pc1x_parameter_view_projection.py` (`build_views`); the DTO schema is `schemas/pc1x-parameter-view-v0.1.schema.json`.
- Do not treat the view JSON as a writable patch, serializer, hardware state, or a source of confirmed PC1X capabilities.
- The projection currently emits 56 candidate cards; missing Program/Setup/FX/controller families must be represented in navigation as `not_catalogued`, not as device unsupported.

## UI acceptance checks for PC1X-036
1. Show every stable `parameter_id` once in a searchable list; do not create independent identities for repeated layer views.
2. Show `evidence.missing_proof` and `capability.block_reason` without hiding the provenance or unknown OS/algorithm.
3. All 56 candidate cards must have disabled edit affordances; do not map read-only `display.value` to an editable control.
4. Unknown unit/range/value/OS/algorithm must remain visibly unknown; never fill in guessed ranges or defaults.
5. If input cardinality, identity, order, evidence or allowlist fails validation, show an actionable catalog error and do not silently load partial writable data.
6. Manual edits, imported JSON and any future AI patch must use one independent capability validator; the view DTO cannot grant write permission.
7. Keep the existing canonical Android application and package; do not create a second app.

## Test and evidence boundary
- CI run [44040418386](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/44040418386) concluded `success` for the coordination workflow at commit `58b55a5e5b972e91c87c003808529eeeca116d25`.
- A successful coordination workflow is **not** proof of Android rendering, schema-instance conformance, or PC1X physical behavior.
- Existing `tests/test_pc1x_parameter_view_projection.py` exercises the fail-closed projection with synthetic mutation cases. End-to-end UI checks belong to PC1X-036; no hardware testing is authorized.
- C-PC1X-013 remains in progress until full generated-instance schema validation and independent mapping checks are documented.

## Known limitation and follow-up
The projector assigns `source_kind=PC2_OBSERVATION` to every card and `family=unknown`. This is conservative on family and device editability, but the source label must be audited against per-field provenance before it can be called authoritative. Codex must not use the label as evidence of PC1X support.


## Gate integrativo per PC1X-036 (17/11/2026)
- Prima del rendering, validare **ogni** record con JSON Schema Draft 2020-12, non soltanto la struttura dei campi Python; un record non valido deve impedire il caricamento dell'intero catalogo.
- Aggiungere una prova negativa Android con un singolo record che dichiara `offline_editable=true`, e una con `missing_proof=[]`: entrambe devono produrre errore esplicito, nessuna scheda modificabile e nessuna variazione dello snapshot.
- Mostrare `source_kind=PC2_OBSERVATION` come **attribuzione provvisoria del proiettore**, non come verifica individuale del campo; evitare badge o testi che implicano supporto PC1X.
- Nel report distinguere chiaramente validazione schema Python, test JVM, emulator UI e prove hardware; non trasferire la validazione di un livello all'altro.
