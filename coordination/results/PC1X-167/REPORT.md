# PC1X-167 — Indice incrementale delle evidenze

**Esito: accepted in self-review, non indipendente.** L’indice read-only è ora applicato alla base aggiornata `main`. Non modifica atlante, allowlist, catalogo Android o dati canonici; la cache resta fuori dal repository.

## Base e delta

- Base iniziale: `2bf01e066dec9e7d3e1a9717b1b9937bc0c78bad`.
- Claim: `22f3757` (`task: claim PC1X-167 on refreshed main`).
- Sorgente testata: `c2de1a7b6aa6caed700a318b684ef25a1718ab17`; branch `codex/pc1x-167-evidence-index-main`.
- Il lavoro locale precedente è stato riutilizzato: implementazione e correzione ASCII-safe, senza duplicare il tool. Il branch originale è rimasto intatto. L’audit ha confrontato le proiezioni, inventari e snapshot già presenti; questo tool aggiunge query combinate e cache/invalidation per hash, non una nuova fonte canonica.

## Risultato

`tools/pc1x_evidence_index.py` interroga ID, formato/OS, posizione, dominio osservato con provenienza selezionabile (`pc2`, `pc1x-os101`, `pc1x-os101-dsp`), tier di evidenza e blocker; supporta output testo e JSON. Ogni record separa localizzazione candidata, disponibilità del testo semantico per modello/OS, osservazioni di dominio e autorizzazione. I valori semantici restano nella fonte referenziata; non sono normalizzati o fusi.

L’indice deterministico include commit, file e impronte degli input. La cache esterna al checkout invalida se cambia il contenuto di una fonte canonica, di un riepilogo locale verificato o dell’indicizzatore. I riepiloghi `local_only` sono letti solo se byte e SHA corrispondono al manifest; nessun dump o dato audio è copiato nell’output versionato.

Metriche del checkout testato:

| Misura | Valore | Denominatore / limite |
|---|---:|---|
| Campi e posizioni candidate | 56 | 56; non è verifica universale |
| Mappature strutturali aggregate C-PC1X-089 | 39 | 56; 17 restano UNKNOWN |
| Set di valori osservati PC2 | 52 | 56; non sono domini PC1X |
| Riepilogo OS 1.01 correlato agli ID catalogo | 17 | 56; riepilogo inspector: 18/18 campi |
| Domini OS 2.02 | UNKNOWN | 56 |
| Campi scrivibili Android generali | 0 | 56 |

Il riepilogo semantico aggregato resta `UNKNOWN`; nessuna capacità di scrittura viene derivata dalle osservazioni.

## Test e misure

- Test mirati `python -m unittest tests.test_pc1x_evidence_index -q`: **5/5 PASS**.
- Gate `python tools/run_task_checks.py --base 2bf01e0`: **PASS 12/12**, scope `full`, `dirty=false`, sul sorgente `c2de1a7b6aa6caed700a318b684ef25a1718ab17`. Python: **518 test, 2 skip**. Android: PASS con SDK locale selezionato tramite `ANDROID_HOME` e `ANDROID_SDK_ROOT` solo per il processo.
- Query CLI filtrata (DSP1, posizione `decoded_body_bytes=473`, contesto OS 1.01, valore osservato PC2 `0x02`, tier `STAT_PC2`, blocker `rollback`): **1 risultato**, `dsp1_function_selector_candidate`.
- Profilo cold/warm sullo stesso checkout e cache esterna:

| Misura | Cold | Incremental |
|---|---:|---:|
| Byte sorgente letti | 830.558 | 830.558 |
| JSON analizzati | 12 | 4 |
| Cache letta / scritta | 0 / 161.180 B | 161.180 / 0 B |
| Dimensione indice | 160.955 B | 160.955 B |
| Tempo misurato | 74,105 ms | 75,446 ms |

Gli hash richiedono la rilettura di tutte le fonti: la cache riduce parsing, non byte di sorgente. Questo singolo campione **non** mostra uno speed-up e non costituisce una garanzia prestazionale.

Log del gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-14hcee71`. La cache di prova è rimasta in `%LOCALAPPDATA%/Temp/opencode/pc1x167-main-evidence-cache.json`.

## Limiti

Nessuna prova su emulatore/dispositivo, MIDI/SysEx, audio o hardware; CI non eseguita. La build Android del gate non è una prova strumentale. Dati PC2 e OS 1.01 non sono promossi a semantica PC1X, range valido di scrittura o autorizzazione. Revisione indipendente non eseguita; branch non pubblicato.
