# C-PC1X-085 — Co-variazione strutturale fra campi candidati nel corpus factory OS 1.01

## Obiettivo e contesto

Misurare, offline e in modo riproducibile, **quali dei 18 campi candidati dell'ispettore v2 co-variano fra loro** nei 416 layer del corpus factory OS 1.01, per distinguere campi indipendenti da campi la cui distribuzione cambia al variare di un altro campo. Serve a evidenziare dipendenze strutturali (la missione chiede di registrare le dipendenze per campo), senza attribuire semantica, causalità o scrivibilità.

Base `ac7949033dc8f42580b037875941db16cc1dcb4b`. Dipende da C-PC1X-084 (stessa estrazione dei campi) e da PC1X-160/161 per geometria e ispettore. Riusa i parser e i pin esistenti.

## Ipotesi e predizioni discriminanti

- H1: esistono coppie di campi con dipendenza forte (la mutua informazione osservata è alta; un campo restringe il dominio di un altro).
- H0: i campi sono approssimativamente indipendenti (mutua informazione osservata bassa per tutte le coppie).
- Predizione: i selettori DSP (algoritmo, DSP1/DSP2) e i campi filtro (source1/source2/depth) sono candidati a co-variazione; se non emerge alcuna coppia forte, l'esito è NO-GO. Un'associazione osservata non è causalità né prova di consumer.

## Metodo

1. Fissare e verificare gli input come C-PC1X-084: immagine OS 1.01 `%LOCALAPPDATA%/Pc1xResearch/PC1X-153/firmware.bin` (SHA `be39b32e…b7630`) e provenance `%LOCALAPPDATA%/Pc1xResearch/PC1X-064/object-provenance-final.json` (SHA `58ef70d7…8a318`). Fallire su hash o struttura non corrispondenti.
2. Estrarre i 416 layer e i 18 campi con `primary_records`, `compact_layers(extended=True)` e i field ID di `catalog_fields(extended=True)` più `sound_inspection_extended.FIELDS`. Considerare solo i layer in cui entrambi i campi della coppia sono presenti.
3. Per ogni coppia non ordinata (A,B) calcolare la **mutua informazione osservata** sulle rispettive distribuzioni di valori (log in bit) e il numero di valori distinti condizionati. Ripetere l'estrazione due volte per determinismo.
4. Controlli: coppia di un campo con se stesso → indipendenza non calcolata; campi assenti in tutti i layer esclusi; i layer validi per una coppia devono essere coerenti fra le due estrazioni.
5. Output pubblico solo aggregato: elenco coppie ordinate per mutua informazione, conteggio layer della coppia e flag di dipendenza deterministica (un campo determina l'altro quando ogni valore di A mappa a un solo valore di B). Nessun valore raw proprietario pubblicato.

## Arresto e deliverable

- STOP motivato se un input manca o un record non è analizzabile: riportare il punto esatto.
- Deliverable: `covariation_audit.py` riproducibile, `REPORT.md` e `manifest.json` in `coordination/coordinator-results/C-PC1X-085/`. Output dettagliato `local_only`; in Git solo aggregati, conteggi e hash.
- Nessuna semantica, causalità, unità o scrivibilità; nessuna promozione allowlist. Nessun hardware, MIDI, audio, emulatore o installazione. Un NO-GO (nessuna coppia co-varia) è un esito valido.
