# PC1X-026 — archivio privato per simulazioni sintetiche

| Prima | Dopo |
|---|---|
| Cronologia soltanto in memoria | Save esplicito in `noBackupFilesDir` privato Android; recupero all'apertura, comandi Load e Delete |
| Uscendo si perdeva tutto | Le sole revisioni salvate si ripristinano con cursore undo/redo, timestamp, ID monotoni e digest; le modifiche non salvate restano volatili |
| Nessun formato persistente | Formato sintetico v1 bounded a 2048 byte e 12 revisioni, valori 0–9, SHA-256 per riga e complessivo; controlli di schema, ordine ID, cursore e lunghezza |

`AtomicFile` gestisce commit e rollback; errore di scrittura lascia il salvataggio precedente secondo il contratto Android. Archivio assente, corrotto, versione non supportata e storage indisponibile producono messaggi distinti; il file corrotto non viene sovrascritto automaticamente. Delete elimina solo l'archivio, non la sessione corrente. Nessun dato PC1X, .syx, USB o MIDI è accettato o gestito. [Formato e limiti](../../../docs/android-synthetic-archive.md).

## Verifica

- Commit sorgente `4308b990e583c1e0070332bd611b47e601b2e3b1`.
- 164 test Python e 98 test JVM Android passati localmente (zero saltati, fixture private preesistenti solo locali). I test verificano roundtrip, cursore/redo, ID, isolamento, corruzione, versione futura, limiti e interruzione con **store fake**; quest'ultima non prova `AtomicFile` su dispositivo.
- `testDebugUnitTest assembleDebug assembleDebugAndroidTest` riuscito. Test Compose e test strumentale di recupero con cartella isolata compilati, non eseguiti.
- CI Android: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43665980026 successo; artifact `pc1x-next-debug` disponibile.
- Nessuna installazione, prova grafica o hardware, nessun invio MIDI/SysEx. PC1X-018 resta bloccato; non è un editor PC1X reale.
