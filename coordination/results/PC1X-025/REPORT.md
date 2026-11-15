# PC1X-025 — cronologia di simulazioni sintetiche offline

Il modello esistente `OfflineEditSession` è un'anteprima read-only di frame reali e vieta le modifiche; non è stato alterato né trasformato in un editor. Aggiunto separatamente un modello con quattro valori artificiali 0–9, senza input di frame o file, e pannello nella app canonica Advanced → SysEx. Non usa parser paralleli, MIDI, USB, export o patch.

| Prima | Dopo |
|---|---|
| Nessuna cronologia modificabile di prova | Fino a 12 snapshot sintetici immutabili in memoria, ID monotono, timestamp da clock iniettabile e SHA-256 deterministico del contenuto |
| Nessun confronto tra versioni sintetiche | Selezione A/B, confronto slot, ripristino come nuova revisione annullabile |
| Nessun undo/redo di prova | Undo/redo, reset annullabile; una modifica dopo undo elimina il ramo redo. Modifica idempotente non crea revisioni |

Le copie difensive isolano buffer e revisioni; limite fisso di quattro valori e 12 snapshot. L'interfaccia indica chiaramente simulazione offline e valori non PC1X; la navigazione esistente resta disponibile. Le versioni non sono persistite: si perdono quando la schermata viene rimossa. Nessun significato sonoro, offset PC1X o compatibilità hardware è dedotto. PC1X-018 resta bloccato.

## Verifica

- Commit sorgente `efde1ce44067bd11c79b312508323a5813c7c433`.
- 164 test Python passati; 94 test JVM Android passati localmente, zero saltati con fixture private locali non pubblicate. Test sui limiti, copia dei buffer, idempotenza, timestamp, confronto, reset, restore e ramificazione.
- `testDebugUnitTest assembleDebug assembleDebugAndroidTest` completato; Compose strumentale compilato ma non eseguito.
- CI Android: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43660657102 successo; artifact `pc1x-next-debug` disponibile.
- Nessuna prova visiva tablet/emulatore, screenshot, accesso USB, invio MIDI o test PC1X. Il test JVM di interfaccia pubblica e l'isolamento architetturale non equivalgono a test hardware.
