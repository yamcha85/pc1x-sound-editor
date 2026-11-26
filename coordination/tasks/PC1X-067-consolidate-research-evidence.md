# PC1X-067 — Consolidare le consegne di ricerca per l'editor (P0)

Owner PC1X Next. Dipendenze di revisione PC1X-060, PC1X-061, PC1X-062, PC1X-063, PC1X-064 e PC1X-065. PC1X-059 è gestito direttamente dal coordinatore: riusare la sua integrazione verificata quando disponibile. Base main aggiornata, branch dedicato e PR consolidata. PC1X-066 è già in corso sul tracciamento Note On: escludere il suo branch e le sue modifiche dal consolidamento.

## Obiettivo

Rendere integrabili strumenti, test e metadati delle consegne PC1X-060–064 con una verifica indipendente possibile sul diff, sugli input identificati dai manifest e sui risultati riproducibili. Usare PC1X-065 come riscontro statico già accettato nei limiti della sua review. Il catalogo deve distinguere i progressi strutturali sul banco Primary dagli indizi PC2 e dai dati OS 1.01.

## Riferimenti e strategia

- PC1X-060 `e4aafefbd2465f27cd2d4fab9a5b1da87158f356`, PC1X-061 `f058b3d`, PC1X-062 `229d658`, PC1X-063 `93d0e79`, PC1X-064 `2b6e8f4`, PC1X-065 `2f6c8d5`. Leggere i rispettivi report, manifest e gli eventuali follow-up. Il commit finale di PC1X-060 non è antenato di PC1X-064. Recuperare separatamente il follow-up PC2 e risolvere eventuali conflitti nei manifest senza perdere i riferimenti agli input testati.
- Integrare per dipendenze. Conservare provenienza e attribuzione dei singoli risultati, preservare PC1X-056/057 e il lavoro parallelo del coordinatore su PC1X-059. Si può usare una strategia Git equivalente purché la PR renda verificabile ogni scostamento dai commit consegnati.
- Confrontare `schemas/pc1x-layer-field-atlas-v0.14.json`, `evidence/pc1x-field-proof-cards-v0.1.json` e l'inventario C-PC1X-062. Dove il percorso relativo è ancorato, annotare come evidenza contestuale read-only Program/layer/DSP OS 2.02 con collegamento alle prove. Documentare i confini dei record, il caso riservato e i risultati nulli. Evitare duplicazione degli ID e promozioni di semantica, lettura sul dispositivo o scrivibilità. Se una precondizione non regge, indicare quale prova manca e lasciare quella parte fuori dal diff.

## Consegna e criteri

- PR contro main con tabella task → commit sorgente → esito e motivazione. Per ogni risultato indicare comando, SHA-256 degli input, test/replay eseguiti, limiti e artefatti Git o local_only. Verificare almeno 128 record / 416 finestre, 55 tabelle di salto e 1.760 oggetti / 521 Program sui rispettivi input, oppure registrare lo scarto riproducibile. Conservare distinti risultati strutturali e claim semantici.
- Test mirati e suite completa `python -m unittest discover -s tests`, compilazione Python, controllo schema e catalogo generato, controlli di promozione e delle due code. Se il catalogo impacchettato o i sorgenti Android cambiano, aggiungere Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` e riportare pass, skip e build. Per i replay che richiedono gli input local_only, registrare l'hash verificato oppure l'effettiva indisponibilità dell'input.
- Report e manifest in `coordination/results/PC1X-067/`. La PR e il report devono consentire al coordinatore di verificare e decidere le accettazioni. Aggiornare soltanto lo stato del proprio task nella coda Codex. Le decisioni di review e la coda coordinatore restano al coordinatore.
- Solo offline, in lettura. Nessun MIDI/SysEx, installazione o uso di hardware. Firmware, ROM, dump, payload proprietari, disassemblati integrali e segreti restano local_only. Nessun emulatore CPU32 completo. Allowlist e compatibilità dichiarata invariate.
