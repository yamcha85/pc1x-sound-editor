# C-PC1X-084 — Variabilità dei campi candidati nel corpus factory OS 1.01

## Obiettivo e contesto

Misurare, in modo offline e riproducibile, **quali dei campi candidati estratti dall'ispettore variano davvero nel corpus factory OS 1.01** e quali restano costanti. Serve a distinguere, con evidenza strutturale, i candidati che si comportano come parametri per-layer in dati reali (variano fra i 128 Program factory) da quelli costanti o sempre assenti (possibile default condiviso oppure offset mal mappato). Non attribuisce semantica, unità o scrivibilità.

Base `397d55fc8e922d6ad65ba76f4b633641875888e1`. Dipendenze accettate: PC1X-160/161 per geometria factory 1.01 e ispettore esteso; PC1X-143/145 per l'ispettore. Riusa i parser e i pin esistenti; nessun nuovo parser.

## Ipotesi e predizioni discriminanti

- H1: almeno alcuni campi variano fra i layer/Program factory 1.01. Predizione: esistono field ID con più di un valore distinto su 416 layer.
- H0: tutti i campi sono costanti o assenti. Predizione: ogni field ID ha un solo valore distinto (o è sempre assente).
- Per ogni campo il risultato discriminante è il numero di valori distinti e il conteggio presenti/assenti. Un field ID costante su tutti i layer non è un parametro dimostrato: è un default condiviso o un offset da rivedere, non una prova di scrivibilità.

## Metodo

1. Fissare e verificare gli input: immagine OS 1.01 `%LOCALAPPDATA%/Pc1xResearch/PC1X-153/firmware.bin` (SHA-256 `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`) e provenance `%LOCALAPPDATA%/Pc1xResearch/PC1X-064/object-provenance-final.json` (SHA-256 `58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318`). Fallire su hash o struttura non corrispondenti.
2. Estrarre i 128 record Primary con `primary_records` (isi), i `sizes` da `native_loader.initialized_tag_sizes`, e i campi con `catalog_fields(extended=True)` e `compact_layers(record, sizes, extended=True)`. Qualsiasi record o layer che non si analizza causa STOP, non un risultato parziale.
3. Per ogni field ID accumulare, sui 416 layer: conteggio presente/assente, valori distinti con frequenza, minimo/massimo. Nessun valore raw proprietario pubblicato: solo aggregati (conteggi e insiemi di valori quando non identificano contenuti proprietari).
4. Controlli: ripetere l'estrazione (determinismo → stessi aggregati); un input con hash errato deve fallire; un field ID assente in tutti i layer deve restare "assente", non diventare 0; il numero di layer per Program deve restare 1–4 e sommare 416.

## Arresto e deliverable

- STOP motivato se un input manca o un record non è analizzabile: riportare il punto esatto senza completare con dati parziali.
- Deliverable: `variability_audit.py` riproducibile, `REPORT.md` e `manifest.json` in `coordination/coordinator-results/C-PC1X-084/`. Output dettagliato locale `local_only`; in Git solo aggregati, conteggi e hash.
- Nessuna semantica, unità, scrivibilità o promozione dell'allowlist. Nessun hardware, MIDI, audio, emulatore o installazione. Un NO-GO (tutti costanti o non analizzabili) è un esito valido.
