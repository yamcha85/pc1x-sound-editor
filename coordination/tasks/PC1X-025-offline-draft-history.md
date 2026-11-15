# PC1X-025 — Android: cronologia draft offline, undo/redo e snapshot sintetici senza export

**Priorità 1 · pending · dipendenze PC1X-016, PC1X-017, PC1X-021, PC1X-022.**

## Scopo
Migliorare l'app Android canonica tablet-first, senza aggirare il blocco PC1X-018 sui parametri reali: aggiungere un motore **separato e interamente offline** per versionare bozze sintetiche in memoria, confrontare due snapshot e ripristinare versioni precedenti. Non chiamarlo editor PC1X validato e non abilitare modifica di offset reali.

## Deliverable
1. Esaminare il modello draft/preview e i test Kotlin già presenti; riusare senza creare un'app o un parser paralleli.
2. Definire snapshot immutabili con ID/versione, timestamp controllabile nei test, origine `synthetic`, digest deterministico e limiti su memoria/numero revisioni. Nessun file originale .pc2/.syx necessario.
3. Implementare undo/redo e reset draft con semantica documentata; dopo una nuova modifica eliminare il ramo redo. Nessun salvataggio su PC1X, esportazione SysEx, MIDI TX o patch di byte non riconosciuti.
4. Integrare nell'app Android esistente una schermata/azione touch per anteprima cronologia **solo su fixture sintetica** (se fattibile senza alterare navigazione esistente). Etichettare chiaramente 'simulazione offline'.
5. Test JVM su snapshot, idempotenza, undo/redo, limiti, isolamento dei buffer e impossibilità di produrre side effect MIDI. Build CI Android con APK e androidTest compilati; non dichiarare QA tablet se non eseguita.
6. Report, manifest, screenshot solo se realmente acquisiti, limiti e commit. Non sbloccare PC1X-018 né considerare verificati mapping/OS/hardware.

## Criteri di accettazione
Il motore sintetico e i test devono essere riproducibili e la build CI verde; la UI deve essere identificata come simulazione offline. Nessun invio MIDI, nessun accesso USB, nessun file proprietario versionato. La prova su tablet/emulatore rimane esplicitamente distinta.
