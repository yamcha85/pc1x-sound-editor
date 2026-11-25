# PC1X-059 — Differential Discovery Engine: reverse engineering semantico guidato dai dati (P0, sfidante)

## Perché potrebbe sbloccare il progetto
Il collo di bottiglia è scoprire **quali byte rappresentano davvero quali parametri**, con dipendenze tra algoritmo/DSP e differenze PC2 vs PC1X. Realizza uno strumento di ricerca riproducibile, non un altro editor. Il risultato deve ridurre il lavoro manuale per nuovi parametri, senza fingere che PC2 dimostri PC1X.

## Confini e precedenze
Leggere missione V3, atlante `schemas/pc1x-layer-field-atlas-v0.14.json`, evidenze locali autorizzate, inventario C-PC1X-062, contratto C-PC1X-063 e codice di validazione/decodifica esistente. **Non** duplicare PC1X-054 (adapter Android) o PC1X-058 (preview Filter Coarse). Branch separato; nessuna modifica dell'allowlist. Nessun MIDI, Program write, hardware o automazione GUI non autorizzata. Nessun dump o audio privato su GitHub.

## Implementazione richiesta
1. **Dataset adapter locale**: CLI Python offline che legge coppie A/B *già disponibili localmente* e un manifest JSON di esperimento con origine PC2/PC1X, OS (anche UNKNOWN), Program/slot/layer/algoritmo, azione GUI osservata, hash, codec, dimensione, timestamp solo se noto. Non richiedere file proprietari nel repo. Distingui frame SysEx e decoded body, verifica integrità e baseline; rifiuta mismatch e campi mancanti con diagnostica.
2. **Diff engine byte-accurate**: normalizza body e identifica intervalli modificati, offset assoluti e relativi a layer (prefix 290, stride 232 SOLO quando layout dimostrato), xor/bitmask, multi-byte endian *ipotesi*, cambi indotti, regioni comuni vs layer. Non attribuire nomi ai byte automaticamente.
3. **Inferenza controllata**: su più esperimenti A/B individua candidati consistenti, correlazioni tra selector DSP e dipendenze, cambi congiunti, possibili bitfield e tabelle discrete. Rileva confondenti (modifica GUI multipla, auto-normalizzazione, reset di valori dipendenti, diverso Program/algoritmo). Emetti ipotesi ordinate con motivazione e **controesempi**, separando rigorosamente `PC2_GUI`, `PC1X_READBACK`, `PC1X_AUDIO`, `SYNTHETIC`. Mai 'verified writable' sulla sola base di un diff.
4. **Active learning senza hardware**: classifica le lacune e suggerisci fino a 2 prossimi esperimenti *solo come proposte* con guadagno informativo, risultato discriminante e rollback/preflight. Prima riusa evidenze esistenti. Se dataset reale insufficiente, dichiara insufficienza e usa fixture sintetiche etichettate.
5. **Export machine-readable**: `discovery-report.json` con schema versionato, ID candidati già esistenti quando possibile, provenance, hashes (non bytes proprietari), support/refutation, confidence *motivata*, blockers, next experiment. Facoltativo HTML statico o Markdown per ispezione; **nessuna promozione automatica** ad atlas/allowlist.
6. **Prova su evidenze storiche**: tenta la ricostruzione dei casi Filter Coarse rel184/abs474, DSP1 rel183 e clipping rel227, DSP2 rel199, keymap rel162; mostra quali sono davvero riproducibili e quali solo riportati in documenti. Se mancano i raw, non inventarli: produci risultati document-only.
7. **Test seri**: unit test sintetici per singolo byte, bitfield, multibyte, 4 layer, spostamento header, mutazione multi-offset, rollback, baseline diversa, OS sconosciuto, campioni insufficienti, confondenti, input corrotto e determinismo. Esegui regressioni Python; Android non va modificato.

## Deliverable
`tools/pc1x_discovery/` (o percorso coerente), test, `schemas/pc1x-discovery-report.schema.json`, `coordination/results/PC1X-059/REPORT.md` e `manifest.json`. Mostra un comando riproducibile, un esempio sintetico, almeno un'analisi document-only storica e un piano per applicare il motore a dati locali non pubblicabili.

## Gate di accettazione
Report riproducibile, nessuna fuga di dati, risultati deterministici, separazione di provenienza, ipotesi confutabili e test negativi. **Successo non significa più parametri writable**: significa poter investigare sistematicamente i prossimi 56+ parametri e scegliere test fisici molto più informativi. Nessun GUI scraping/PC2 Manager se non già disponibile e autorizzato.
