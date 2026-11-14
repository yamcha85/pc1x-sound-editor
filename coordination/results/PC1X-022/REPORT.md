# PC1X-022 — confronto locale read-only

Nel codice canonico Android, la sezione Advanced → SysEx permette di scegliere due file tramite SAF e confrontare in memoria i Program osservati. La lettura è limitata a 1500 byte; errori, checksum, header, dimensioni e confronto senza differenze sono distinti. Hash abbreviati, conteggio layer e differenze raw con posizioni candidate non indicano parametri sonori convalidati. La richiesta Android di contenuti locali è un'indicazione al provider, non una garanzia contro provider remoti.

Prima: il motore diff non aveva una UI dedicata per due file SAF. Dopo: selezione A/B, confronto e cancellazione in memoria con lista scorrevole; nessuna scrittura dei dump, esportazione o invio MIDI introdotti. Le schermate preesistenti restano disponibili; il blocco globale dell’orientamento è rimosso per consentire anche portrait, che richiede verifica visiva.

## Verifica

- Commit sorgente: `513dc281973160929d14537b2274a0edb8f34a3e`.
- Test Python: 157 passati. Test JVM Android: 85 passati localmente (incluse fixture private locali, non pubblicate).
- `testDebugUnitTest assembleDebug assembleDebugAndroidTest`: completati localmente; test Compose strumentali compilati ma non eseguiti.
- CI Android e APK: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43651111653 completata con successo; artifact `pc1x-next-debug` disponibile.
- Nessuna prova visiva su tablet, nessun collegamento o interazione con hardware, nessun screenshot acquisito. Nessuna conclusione su compatibilità PC1X o OS 2.02. Il confronto non è un editor; PC1X-018 resta bloccato.
