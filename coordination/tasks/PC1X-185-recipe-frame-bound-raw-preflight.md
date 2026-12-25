# PC1X-185 — Ricetta v0.2 legata al frame sorgente per il raw preflight

Owner PC1X Next · Priorità P1. Base/task start `6142bf960070476b0999cb676424a6d33f919421`; branch `codex/pc1x-185-recipe-frame-bound-raw-preflight`.

## Obiettivo e fatti di partenza

Fornire un binding **byte-per-byte** fra una ricetta di ricerca e lo snapshot locale selezionato, così che il preflight possa mostrare i raw candidati del solo layer dichiarato. PC1X-184 offre oggi riferimenti per ID e per tutti i layer ma li marca correttamente come non associati alla ricetta.

- PC1X-183 valida ricette v0.1 `research_only`; PC1X-179 fornisce snapshot locali checksum/hash verificati; PC1X-184 associa i due solo come riferimenti non legati.
- Lo schema v0.1 non contiene hash Program sorgente né layer per parametro. Il digest dimostra identità dei byte del frame, non identità Program, modello, OS installato o semantica.
- Codec, interpretazione dei campi, valori correnti semantici, dominio e scrivibilità restano UNKNOWN. Nessun campo diventa modificabile.

## Risultato richiesto

Introdurre uno schema autonomo v0.2, mantenendo v0.1 invariato e supportato:

- v0.2 richiede `source_program` con `sha256` lowercase a 64 caratteri e `layer_count` 1–4;
- ogni parametro v0.2 richiede `layer_index` intero 0-based 0–3;
- la preview usa il raw snapshot solo se il frame caricato ha SHA-256 esattamente uguale e `layer_count` corrispondente; per un ID candidato mostra soltanto gli offset/byte del layer selezionato;
- con hash assente/non corrispondente, count discordante, layer non presente o ID sconosciuto, nessun byte viene attribuito alla ricetta; esporre il motivo in forma leggibile e fail-closed.

Anche quando l’hash coincide, l’interfaccia deve dire che è dimostrata soltanto l’identità dei byte del frame. OS, identità musicale/Program, semantica, unità, dominio e capacità di modifica restano UNKNOWN. Il valore richiesto non viene confrontato con i raw e non si produce un diff.

## Passi, scope e criteri osservabili

1. Aggiungere una versione distinta, ad esempio `schemas/sound-recipe-schema-v0.2.json`, conforme a JSON Schema Draft 2020-12 e con `additionalProperties: false`. Non cambiare retroattivamente `sound-recipe-schema.json` v0.1.
2. Estendere il validatore Android con una diramazione esplicita v0.1/v0.2. v0.1 mantiene esattamente il comportamento PC1X-184; `candidate_unverified`, `validated_program_sysex` e versioni sconosciute restano rifiutate.
3. Per v0.2 associare raw soltanto dopo il match esatto di SHA e layer count; richiedere layer presente e ID nel catalogo/snapshot. Il campo `sysex_metadata.sha256` non è un sostituto dell’hash sorgente.
4. UI: mostrare distintamente hash dichiarato, hash snapshot e stato del binding; per il caso positivo mostrare solo il layer richiesto come `candidate raw`, mai “current value”. Per ogni esito negativo non mostrare byte attribuiti alla ricetta. `canApply=false`, nessun confronto o staging.
5. Test sintetici per regressione v0.1, binding v0.2 positivo (solo layer selezionato), hash mismatch, layer-count mismatch, layer assente, ID sconosciuto, schema/campi errati, `canApply=false` e frame/sessione immutati. Validare anche lo schema v0.2 con controlli positivi e negativi.

Budget: un nuovo schema, una diramazione del parser, UI di stato e test. Nessuna modifica al catalogo, allowlist, codec o serializer; nessun export recipe+raw. Fermarsi con preview v0.1 invariata e v0.2 rifiutata se non si riesce a dimostrare il binding esatto senza ambiguità.

## Sicurezza e consegna

Usare solo fixture sintetiche già versionate; niente recipe reale, dump privato o nuovo byte raw in Git. Nessun Program, campo o OS viene promosso. Vietati diff semantici/raw, staging/apply, serializer, MIDI/SysEx, installazione, emulator, dispositivo e prove fisiche. PC1X-054 resta blocked; PC1X-098/099/070 e i task hardware restano sospesi/bloccati.

Deliverable: schema v0.2, parser/UI, test JVM/schema, `coordination/results/PC1X-185/REPORT.md` e `manifest.json`; gate completo `python tools/run_task_checks.py --base 6142bf960070476b0999cb676424a6d33f919421`. Riportare esattamente SHA, PASS/FAIL, skip, limiti e self-review; nessun claim runtime o di review indipendente se non svolta.
