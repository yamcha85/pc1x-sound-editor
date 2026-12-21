# PC1X-174 — Mostrare i riferimenti FX nella vista Program importato

**Esecutore:** PC1X Next · **Priorità:** P0 (incremento della raccomandazione editor).

## Obiettivo e perimetro

PC1X-173 porta i riferimenti FX nel pannello SysEx Capture Vault. Aggiungere lo stesso pannello read-only alla vista di Program caricato localmente (`ResearchLayerView`), così l'utente vede i riferimenti FX accanto ai candidati layer nella schermata di import offline.

Il perimetro è solo il file Program selezionato dall'utente via SAF e la UI che già ne mostra `OfflineEditPreview`/`ResearchLayerView`. Non riaprire PC1X-018 o implementare editing: non modificare `OfflineEditSession`, il modello v1–v3 dei rapporti JSON o il formato import.

## Implementazione circoscritta

1. Riusare `ExperimentalFxInspector`, il catalogo Android mantenuto identico a `evidence/pc1x-program-common-fx-observed.json` e `FxEvidencePanel` di PC1X-173; nessuna nuova mappa di ID o label.
2. Ispezionare solo una copia difensiva dei byte originali già conservati dalla sessione importata. Non leggere il draft, non modificare il file, non aggiungere esportazione o trasmissione.
3. Se il frame non è supportato dall'ispettore FX o il catalogo manca/non è valido, mostrare un messaggio esplicito senza label semantiche. Non ricostruire o normalizzare frame, byte o contesto per forzare un risultato.
4. Conservare il caveat sul frame non autenticato, i raw/UNKNOWN e i limiti `body+49`; i label sono confronti con punti dichiarati, non valori verificati.
5. Test sintetico end-to-end importer → inspector → vista UI, incluse una forma supportata e una non supportata. Aggiungere test di presentazione; eseguire JVM, Compose pertinente quando disponibile, APK e `python tools/run_task_checks.py --base <SHA-inizio-task>`.

## Accettazione e limiti

- Dalla vista di Program importato, il pannello FX appare solo se il frame originale è accettato dal decoder esistente; una forma sconosciuta resta chiaramente non interpretata.
- La UI non modifica la sessione né dichiara autenticati Program/slot/OS/restore/provenienza.
- Nessun firmware o dump reale nelle fixture o nei risultati; nessun invio, modifica a file selezionati, installazione, MIDI, audio o prova fisica.
- REPORT, manifest e self-review in `coordination/results/PC1X-174/`.
