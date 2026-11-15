# PC1X-030 — classi MIDI produttive con API Android simulate

**Eseguiti 6 test strumentali su emulatore Android 11: 6 passati, 0 errori e 0 saltati**, di cui tre nuovi esercitano `AndroidMidiManager` e `DirectUsbMidi` di produzione. L'XML effettivo è allegato in `instrumentation-results.xml`. [Run CI emulatore 43683387466](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43683387466), [artifact report e log](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43683387466/artifacts/14149254173).

| Prima | Dopo / evidenza |
|---|---|
| Test lifecycle del solo gate e di un modello USB fake | Tre test istanziano le **classi produttive** su Android e sostituiscono `MidiManager`/`UsbManager`, dispositivi e connessioni con mock; tre test precedenti PC1X-029 eseguiti nuovamente |
| Nessuna osservazione diretta delle chiamate del manager | Con `MidiStartupGate` reale e contesto isolato, nessun uso del mock MIDI/USB al cold-start, registrazione una volta dopo opt-in ripetuto, nessuna apertura device senza dispositivi, stop e foreground senza nuovo opt-in |
| Generazioni e chiusura USB provate solo su modelli | Su manager reale con dispositivi mock: callback della vecchia generazione chiude il device stale una volta e non apre RX; nuova sessione apre la porta RX mock, non apre `openInputPort`, e device/porta vengono chiusi una volta. Su `DirectUsbMidi` reale, chiusura durante `claimInterface` mock porta a un release e una close, senza ready né ulteriori chiamate/bulk transfer |

L'iniezione sfrutta un `ContextWrapper` solo nel test, nessun adapter o comportamento produttivo è stato modificato. Mockito è dipendenza **solo androidTest**; API 30 supporta mocking inline delle classi finali. Fonti: [documentazione Mockito Android](https://github.com/mockito/mockito/blob/main/mockito-core/src/main/java/org/mockito/Mockito.java), [Dexmaker](https://github.com/linkedin/dexmaker). L'audit prima della scelta è in `PRE_REFACTOR_AUDIT.md`.

## Verifiche e limiti

- Commit sorgente `67a1bac94aadf7b72af40071d1e0703d3ec2c26a`; build Android ordinaria [43683387500](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43683387500) riuscita con artifact APK. 176 test Python locali passati; build JVM e compilazione androidTest locali riuscite.
- Le chiamate Android sopra sono effettuate su **oggetti mock**, non servizi MIDI o USB Android reali. Le prove USB coprono l'interleaving specifico durante il claim, non tutti gli interleaving possibili dopo assegnazione connessione/onReady, né il driver CH345. Il gate usato dal test è reale ma creato dal test: non è una prova end-to-end dell'intera `MainActivity`.
- Nessun tablet, interfaccia fisica, PC1X, MIDI/SysEx in ingresso o uscita, firmware, scrittura, screenshot o compatibilità OS verificati. Il risultato è limitato ai casi simulati; PC1X-024 rimane in stato precedente in attesa della review del coordinatore.
