# C-PC1X-051 — matrice di priorità OS 1.01

Artefatto: `evidence-priority-matrix.json` (56 record, ID e offset copiati dall'atlante v0.14; classificazione conservativa).

- 56/56 `write_status=not_authorized`, nessun parametro promosso.
- 2 record priorità 1: `keymap_id_candidate` e `filter_coarse_candidate_unverified`, unicamente perché esiste una dichiarazione storica esterna di roundtrip di un byte; non è verifica semantica né autorizzazione a scrivere.
- 1 ulteriore record stereo/keymap a priorità 2; altri record a priorità 3 secondo euristica di famiglia. La priorità indica il tipo di evidenza mancante, non la probabilità di supporto hardware.
- Classi euristiche: keymap/stereo 3, filter 7, pitch 6, amp/pad 7, envelope 17, LFO 10, DSP 3, FUN 3. Sono etichette di navigazione, non mappa completa del motore.
- Per ogni campo sono espliciti OS1.01, offset relativo, dimensione, confidenza semantica non verificata, tipo di prova mancante e divieto di scrittura.
- Prossima attività hardware solo previa autorizzazione specifica dell'utente; questa matrice non richiede né autorizza MIDI outbound, SysEx o prove fisiche.

Verifica eseguita: parsing JSON dell'atlante originale via GitHub, generazione di 56 ID e conteggi per famiglia; nessun test fisico o suite Python. Questo risultato non sostituisce C-PC1X-050, il cui gate di test eseguibili resta separato.
