# PC1X-042 — suite semantica su checkout aggiornato

Data: 2026-11-21
Checkout source testato: `0ccf0ef25998d83de00d9f74d74fc80b3241c22a` (main aggiornato). Riesecuzione effettuata sul merge `b264b90b59611d0c549d4121189d731a2a3fac1b`, con gli stessi file di schema, test e CLI di main.
Ambiente: Python 3.12.14, `jsonschema` 4.26.0, Windows 11 x64.

## Risultati

| Prova | Comando/variante | Exit | Esito |
|---|---|---:|---|
| Unit test contratto | `python -m unittest discover -s tests -p 'test_pc1x_semantic*.py' -v` | 0 | 16/16 passati |
| Fixture sintetica valida | `python -m tools.validate_pc1x_semantic_document schemas/examples/pc1x-semantic-contract-v1-synthetic.json` | 0 | `VALID: semantic metadata only; NOT authorization to write PC1X` |
| Capability `writable=true` | stessa CLI su copia JSON temporanea con `parameters[0].capability.writable=true` | 1 | Rifiutata: lo schema richiede `false` |
| JSON malformato | stessa CLI su JSON temporaneo incompleto | 2 | `VALIDATION ERROR: Expecting value: line 1 column 19 (char 18)` |

I tre casi CLI sono stati eseguiti tramite il modulo, non modificando né schema né fixture ufficiale. I documenti negativi sono stati creati in una directory temporanea e rimossi automaticamente; solo i log restano versionati. La suite copre schema, invarianti, campi sconosciuti, contesto OS, identità duplicate, domini invertiti e rifiuto della scrittura.

## Artefatti e riproducibilità

Consegna GitHub: [PR #3](https://github.com/yamcha85/kurzweil-pc1x-research/pull/3), branch `codex/pc1x-042-semantic-validation-execution`, draft per review coordinatore.

I comandi completi e le rispettive uscite sono in `unittest.log` e `cli-cases.log`; versioni ambiente in `environment.txt`. `manifest.json` contiene SHA-256 e dimensioni di schema, fixture sintetica, validatori, test e log.

Nessuna anomalia: exit code osservati 0/1/2 come atteso. Non sono stati modificati file Android o test PC1X-041; nessun MIDI, device, Program reale o file proprietario è stato usato. La validazione dimostra il comportamento del contratto metadata sul checkout indicato, non autorizza scritture sullo strumento.


## Riesecuzione finale dopo riallineamento a main — 2026-11-21

Dopo aver integrato l'ultimo \`main\` nel branch del task (sorgente verificata: \`a1d2999\`), ho rieseguito la suite semantica: **16/16 PASS**. La fixture sintetica valida termina con exit 0; la variante temporanea \`writable=true\` è rifiutata con exit 1; il JSON malformato termina con exit 2. I log aggiornati sono \`final-semantic-tests.log\` e \`final-cli-cases.log\`. Nessun file Android, firmware o Program è stato modificato; nessun device/MIDI/SysEx è stato usato.
