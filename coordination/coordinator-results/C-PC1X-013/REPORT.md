# C-PC1X-013 — Prima consegna: contratto di vista fail-closed

## Proiezione read-only per PC1X-036

Il DTO di vista è distinto dal modello di editing/serializzazione e **non abilita mai scrittura**. Per ogni record sorgente:

```json
{
  "schema_version": "pc1x-parameter-view/0.1",
  "parameter_id": "synthetic-example",
  "scope": {"program": null, "layer": null, "algorithm": null, "os": "unknown"},
  "taxonomy": {"family": "unknown", "catalog_status": "candidate"},
  "display": {"label": "Synthetic example", "value": null, "unit": null, "domain": null},
  "evidence": {"source_kind": "PC2_OBSERVATION", "pc1x_verified": false, "missing_proof": ["device semantics"]},
  "capability": {"readable": "unknown", "offline_editable": false, "device_writable": false, "block_reason": "Not independently verified on PC1X"},
  "dependencies": {"known": [], "completeness": "unknown"}
}
```

L'esempio è sintetico, non un campo PC1X reale. `null` e `unknown` sono valori intenzionali: non inferire range, enum, unità, algoritmo o OS da offset e nomi. La UI mostra il campo e il motivo del blocco; un widget editabile è ammesso solo quando un distinto modello di capability, contestuale e documentato, lo autorizza.

## Invarianti e test di accettazione per il futuro mapping

1. Ogni ID sorgente ha esattamente una scheda base; le proiezioni per layer non diventano ID indipendenti né nuove capability.
2. Nessuna scheda perde `missing_proof`, provenienza PC2/PC1X, incertezza OS o contesto algoritmo ignoto.
3. Con la baseline corrente, **56/56** schede candidate hanno `offline_editable=false` e `device_writable=false`; l'allowlist generale è vuota.
4. Famiglie senza record (FX, controller, Program/Setup) devono comparire come `not_catalogued`, mai `unsupported_by_device`.
5. Patch JSON esterna, input manuale e import file devono convergere allo stesso controllo di capability; una modifica rifiutata non altera snapshot, history o bytes serializzati.
6. I test di UI su emulatore e integrazione Android appartengono a Codex PC1X-036/037/038; questo documento non ne attesta l'esecuzione.

## Stato e limiti

Prima specifica documentale consegnata; mancano schema JSON formale e test di proiezione automatici. C-PC1X-013 resta **pending/in sviluppo successivo**. Nessun hardware, MIDI, SysEx o codice Android. Allowlist 0/56.

## Schema e guardie statiche (17/11/2026)

- Schema JSON Draft 2020-12 in `schemas/pc1x-parameter-view-v0.1.schema.json` (commit `50072aed`): identità, scope, tassonomia, display, evidenze, capability e dipendenze obbligatori; campi ignoti rappresentabili con `null`/`unknown`.
- `offline_editable` e `device_writable` sono entrambi vincolati a `false` nello schema v0.1. È **solo** una vista read-only della baseline corrente; una futura promozione richiederà schema/versione e prove distinte.
- Quattro test statici standard-library in `tests/test_pc1x_parameter_view_contract.py` (commit `145b1785`) controllano sezioni obbligatorie, blocco delle modifiche, incertezza esplicita e `not_catalogued` distinto da unsupported.
- **Non eseguiti localmente in questa sessione**: il codice è stato pubblicato tramite connettore GitHub; CI push non attestata dal connettore. I test controllano la struttura dello schema, non la validazione di istanze né la proiezione reale di tutti i 56 candidati.
- Restano da aggiungere fixture sintetiche positive/negative e validatore di mapping dei 56 record prima di chiudere C-PC1X-013. Nessun dato reale, hardware o MIDI.

## Test di istanze sintetiche (17/11/2026)

Esteso `tests/test_pc1x_parameter_view_contract.py` con `test_synthetic_view_fixtures_against_schema`: istanza candidata read-only valida, famiglia FX non censita valida, e sette casi negativi (block_reason mancante, capability write/edit true, OS vuoto, layer fuori 1–4, prova vuota, proprietà estranea). Commit `4cf2035657633f62fcd448c03f73544d6db537b0`.

**Limite tecnico:** il validatore ricorsivo interno al test interpreta soltanto i keyword JSON Schema utilizzati attualmente (type, required, properties, additionalProperties, const, enum, uniqueItems, items, minLength, minimum, maximum); non sostituisce una validazione completa Draft 2020-12. Non sono stati eseguiti test localmente o CI in questa sessione. Manca ancora il mapping automatico dei 56 record reali: C-PC1X-013 resta in_progress. Nessun dato proprietario, hardware, MIDI o scrittura.


## Proiezione automatica dell'atlante (17/11/2026)

Creato `tools/pc1x_parameter_view_projection.py` (commit `b2f7f294`): genera 56 schede di vista JSON dalla coppia atlante/matrice, con ID stabile, nessuna inferenza di OS, famiglia, algoritmo o valori e con `offline_editable=false` e `device_writable=false`. La proiezione si arresta se cardinalità, allineamento ID/ordinali o allowlist cambiano; non è un codec, un serializer o una prova di leggibilità fisica. La famiglia è deliberatamente `unknown` per tutti i 56 campi, finché non esiste una tassonomia verificata.

Aggiunti quattro test in `tests/test_pc1x_parameter_view_projection.py` (commit `de73b7dd`) per cardinalità, blocco scrittura, rimozione e riordinamento. Controllo statico diretto sui JSON tramite connettore GitHub: 56 record in entrambi, 56 ID allineati, ordinali 1–56, allowlist vuota. **Test Python non eseguiti in questo ciclo e CI push non attestata**: la query del connettore per il commit ha restituito zero workflow (filtra le PR). Non dichiarare verde.

Prossimi passi: eseguire test Python e validazione completa dello schema; collegare la proiezione alla UI Android solo tramite task Codex PC1X-036. Non è stata modificata la coda Codex né sono stati effettuati test Android, MIDI o hardware. C-PC1X-013 resta in_progress.

## Field-specific evidence correction (17/11/2026)

Direct audit of all 56 matrix rows confirmed nonempty missing_proof and field_role, and explicit false write flags. Only keymap_id_candidate and filter_coarse_candidate_unverified have reported_device_ab; these are isolated external reports, not verified full-field semantics. The projection previously replaced specific proof gaps with one generic string. Fixed in 7f84a0924b0d512afe871210582ca9014931d184: preserve the exact row missing_proof and device_field_level_status in the view while keeping PC1X verification false, OS unknown and both edit flags false; reject inconsistent per-field write flags or missing evidence. Three regression tests added in 871607cd2b13098a8d57e99fd25273edca9bc49d. Python tests not executed here; PR-filtered Actions query for prior HEAD returned no runs. Remaining: execute projection/schema tests and handoff to PC1X-036. No queue changes, Android or hardware operations.

## Regression guards aggiuntive (17/11/2026)

Commit `6cda0b8acbdf9cb1918243c03c23ab4bedb1173a`: tre test offline per rifiutare status hardware vuoto, ID duplicati nell'atlante e allowlist generale non vuota anche con flag di riga false. Questi casi coprono errori di ingestione che altrimenti rischiano schede fuorvianti. Il generatore non è stato modificato; i test Python non sono stati eseguiti in questa sessione, e non costituiscono verifica Android/PC1X. Restano test completi di schema/istanze e integrazione PC1X-036; C-PC1X-013 in_progress. Nessuna operazione MIDI o hardware.

## Guardie semantiche aggiuntive (17/11/2026)

Commit `a7d75932947b9d051a9bc79f5b7db0a7ca54ef63`: aggiunto `tests/test_pc1x_parameter_view_semantic_guards.py`, con due test standard-library sulla proiezione di tutti i 56 candidati: assenza di valori/range/unità inventati e capability read-only; preservazione per ciascun campo di `missing_proof` e `device_field_level_status`. I test sono stati pubblicati, **non eseguiti in questa sessione**; CI push non attestabile dal connettore GitHub, che filtra i workflow PR. Non equivalgono a verifica dello schema Draft 2020-12 completo, di Android o della PC1X. C-PC1X-013 resta in_progress; prossimo gate: validazione reale delle 56 istanze contro schema e test di integrazione PC1X-036 (Codex).

## Schema hardening (17/11/2026)

Il contratto v0.1 ora vincola anche `evidence.pc1x_verified` a `false` e impone almeno un elemento in `missing_proof` (`minItems: 1`). Prima lo schema ammetteva una scheda marcata PC1X verificata o priva di lacune pur restando bloccata: due rappresentazioni fuorvianti. Commit `5610e1f4b17c13bf834bea13aa908ea0524b10cf`; aggiunto test strutturale di regressione in `be529801bf3e60d9e154c6c7d943556c3b97152d`. Questi vincoli riguardano esclusivamente la baseline read-only v0.1, non impediscono future capability verificate con nuovo contratto. Test non eseguiti localmente in questo ciclo; Actions via connettore espone soltanto run PR e non certifica CI push. Nessuna operazione hardware o Android; allowlist 0/56. C-PC1X-013 resta in_progress.

## Mutation gate delle 56 schede (17/11/2026)

Commit `5dd6b229e2953b52b94c0069639b7c436d01dbc6`: nuovo `tests/test_pc1x_parameter_view_mutation_gate.py`. Valida ciascuna delle 56 proiezioni con `Draft202012Validator` completo, poi muta separatamente quattro proprietà critiche (`pc1x_verified`, `missing_proof`, `offline_editable`, `device_writable`) e richiede il rifiuto di ciascuna istanza alterata. Controlla anche che OS/algoritmo/layer e valore/domain non vengano inventati. Dipendenza esplicita: `jsonschema` (installata dal workflow CI). **Test pubblicati ma non eseguiti direttamente in questo ciclo; CI del nuovo commit non verificata.** Non è una prova di correttezza semantica PC1X, integrazione Android o hardware. C-PC1X-013 resta in_progress fino a validazione e handoff finale.
