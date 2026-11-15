# PC1X-032 — Ripristino navigazione tablet dopo ricreazione Activity

**Priorità 2 · dipendenze: PC1X-031 (accepted).**

## Problema verificato
La QA PC1X-031 mostra che dopo ricreazione Activity la UI ritorna alla bank iniziale e chiude la navigazione Advanced. La persistenza dei dati sintetici salvati funziona, ma non la posizione di navigazione. Obiettivo: migliorare continuità d'uso Android tablet senza intervenire sul codec o sul trasporto MIDI.

## Attività
1. Identificare lo stato UI minimo necessario (bank Program, pagina/sezione Advanced, eventuale selezione layer, scroll solo se giustificato). Distinguere stato temporaneo di navigazione da archivio persistente e dati sintetici salvati.
2. Implementare ripristino attraverso ricreazione Activity/rotazione e process recreation **solo dove testabile** (ad esempio `rememberSaveable`/SavedStateHandle), senza introdurre persistenza illimitata o serializzare dump proprietari.
3. Aggiungere test Android strumentali su emulatore tablet portrait/landscape che navigano in una bank non iniziale, aprono Advanced, ricreano Activity e verificano che la posizione sia recuperata. Testare reset volontario/nuova sessione e limiti dichiarati.
4. Verificare che l'avvio resti offline e non si attivi alcun MIDI/SysEx. Preservare app canonica e test esistenti.

## Accettazione
- Test strumentali **eseguiti** e XML con esiti; build Android/CI verde; nessuna regressione dei test PC1X-031.
- REPORT, manifest con SHA/dimensioni/storage, commit e queue secondo protocollo.
- Specificare chiaramente cosa sopravvive a rotazione, ricreazione Activity, morte processo e riavvio completo; non affermare ciò che non è stato testato.
- Nessun MIDI in uscita, nessun dump PC1X reale, nessun lavoro su editor Windows.
