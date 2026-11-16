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
