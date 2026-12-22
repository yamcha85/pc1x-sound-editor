# PC1X-182 — Collegamento statico della tabella LFO1 OS 1.01

**Esito: NO-GO per un collegamento univoco entro il budget.** È una conclusione circoscritta, non una confutazione del percorso; self-review, non indipendente.

## Evidenza

- Hash e dimensioni delle immagini ufficiali OS 1.01/2.02 e dei riferimenti PC1X-128/153/181 sono stati verificati prima e dopo l’analisi.
- La ricerca mirata trova tre occorrenze del puntatore candidato OS 1.01, zero nel controllo OS 2.02; le sequenze con byte/word order invertito compaiono anch’esse tre volte, mentre gli indirizzi adiacenti ±2 non compaiono. Il dato grezzo non identifica quindi da solo un riferimento univoco. I riferimenti con la forma dell’accesso allo slot A5 sono sei per immagine; il controllo sull’offset adiacente dà un candidato su un lato e nessuno sull’altro.
- Esaminate al massimo due contesti di registrazione, sei istruzioni ciascuno. I contesti sono identici fra le immagini: passano un identificatore a una chiamata indiretta tramite A4 e poi conservano D0 nello slot globale letto dall’handler. Il bersaglio della chiamata e la provenienza del valore restituito non sono risolti; non è possibile collegarli staticamente al record LFO1 già mappato senza una nuova radice.
- La riproduzione locale ha controllato 12 siti istruzione per immagine; anche la prima ispezione è rimasta sotto il budget di 80. Non sono stati eseguiti CFG generali, firmware, replay o emulazioni.

Poiché i controlli endian non separano il puntatore candidato e la catena di inizializzazione termina su una chiamata indiretta, H1 non supera il criterio di univocità. Fermarsi qui è il risultato preregistrato; non è stata cercata un’ulteriore radice.

## Limiti

Il NO-GO riguarda soltanto l’associazione statica dell’inizializzazione OS 1.01 al record candidato. Non prova assenza del collegamento a runtime, non modifica PC1X-181 e non stabilisce associazione runtime Shape 20, semantica sonora, OS installato, compatibilità, dominio o scrivibilità. I campi restano UNKNOWN e read-only.

PC1X-054 resta blocked. PC1X-098/099 e PC1X-070 restano sospesi per preferenza del proprietario. Nessuna UI, allowlist, writer, serializer, payload installabile, MIDI/SysEx, installazione o prova fisica.

## Verifica

Gate: `python tools/run_task_checks.py --base fedd9ee0fa83b1d5f81a8b797e10b6e6e82fd448`. L’esito, lo SHA testato e i controlli saltati sono nel manifest. Il diff è documentale/metadati: full suite e Android non eseguiti.
