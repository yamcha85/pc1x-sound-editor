# PC1X-043 — Miglioramento grafico e UX editor Android

**Codex · P1 · pending · dopo PC1X-041**. Intervenire sull'app Android esistente, senza riscriverla e senza aprire branch aggiuntivi inutili. Se PC1X-042 e' gia' in corso, non interromperlo; non bloccare il lavoro grafico per il completamento di 042.

## Obiettivo
Rendere l'app **piu' moderna, ordinata, leggibile e piacevole su tablet**, mantenendo l'editing profondo dei suoni come priorita'. Migliorare il prodotto realmente esistente, non realizzare soltanto mockup.

## Lavoro richiesto
1. Ispezionare le schermate e l'architettura UI correnti; documentare brevemente i problemi grafici e di navigazione prima di intervenire.
2. Definire uno stile coerente (tipografia, spaziature, gerarchia visiva, colori, stati e icone) con contrasto leggibile, senza decorazioni superflue.
3. Ottimizzare **tablet portrait/landscape**: catalogo parametri, ricerca e filtri, navigazione fra layer e gruppi, dettagli/provenienza, stato read-only, editor sintetico e anteprima/diff JSON dove presenti. Privilegiare densita' informativa e pochi tocchi.
4. Rendere immediatamente distinguibili **parametri candidati/non verificati**, controlli disabilitati e campi sintetici TEST_ONLY; nessun controllo apparentemente modificabile per campi PC1X non autorizzati.
5. Preservare funzionalita' e comportamenti: ricerca, selezione layer, import/export, preview, undo/redo, validazione, guardie canApply=false e nessun MIDI outbound. Non introdurre lag audio o nuove funzioni secondarie.
6. Accessibilita' ordinaria: target touch adeguati, etichette, contrasto e scaling testo. **TalkBack non e' un gate dedicato ora, ma non e' escluso definitivamente**.
7. Eseguire build, test di regressione e QA UI su emulatore/tablet se disponibili; verificare layout portrait/landscape e leggibilita'. Se non disponibili, segnalarlo. Fornire screenshot prima/dopo solo se ottenibili senza dati proprietari.

## Consegna
Codice Android aggiornato, report breve con differenze concrete e prove eseguite, manifest e stato submitted. Non dichiarare test non eseguiti. Nessun merge automatico: review coordinatore.

## Vincoli
PC1X OS 1.01/2.02 non intercambiabili; 56 candidati restano read-only, 0 writable fino a prova autorizzata. Niente TX MIDI, SysEx outbound, firmware, test fisici, AI integrata, split/loop o scope creep.
