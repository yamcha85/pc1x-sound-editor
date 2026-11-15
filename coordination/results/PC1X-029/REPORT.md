# PC1X-029 — QA Android strumentale con trasporto simulato

**Eseguiti tre test Android strumentali su emulatore API 30/Android 11: 3 passati, 0 errori, 0 saltati.** Il report XML effettivo è allegato in `instrumentation-results.xml`. [Run emulatore GitHub Actions 43680363226](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43680363226), commit `b9fca78bb909a543e47610382bc71daee80af716`; [artifact con XML, report e log](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43680363226/artifacts/14147942986). Nessuno screenshot acquisito.

| Prova eseguita | Evidenza e limiti |
|---|---|
| Cold-start, opt-in ripetuto, background/foreground e nuovo consenso | UI Compose e `MidiStartupGate` reali in un `ComponentActivity` di test, con lifecycle Android e trasporto fake. Il fake conta aperture simulate; non intercetta le API del vero `AndroidMidiManager` e il test non avvia `MainActivity` di produzione. |
| Callback precedente allo stop consegnata dopo restart | `RxDiagnosticsCounter` reale, thread/latch controllati e valori sintetici; nessun byte MIDI inviato. |
| Chiusura durante apertura USB | Modello fake deterministico con latch e risorsa simulata. Non prova `DirectUsbMidi`, `UsbManager` o driver reali. |

Il job usa emulatore effimero GitHub, non il tablet dell'utente. Le prove non autorizzano o dimostrano connessioni, ricezione, OS o compatibilità PC1X, e non chiudono le verifiche runtime/USB e race reali di PC1X-024. Nessun MIDI, SysEx, USB fisico o firmware usato. Nessun percorso TX è stato aggiunto.

## Ulteriori verifiche e tentativi

- Build locale `testDebugUnitTest assembleDebug assembleDebugAndroidTest` riuscita; 176 test Python locali passati. La CI Android ordinaria [43679092488](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43679092488) è riuscita.
- Primo job [43679092456](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43679092456): controllo accesso `/dev/kvm` fallito prima dell'emulatore.
- [43679215997](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43679215997): emulatore software avviato, poi ADB `settings` ha riportato `Broken pipe`, prima dei test.
- [43680079622](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43680079622): KVM abilitato su runner effimero, emulatore avviato, script fallito perché l'action usava `sh` con `pipefail`. Corretto eseguendo uno script Bash; il run finale è verde e il suo XML è stato verificato.
