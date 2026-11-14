# PC1X-023 — inventario MIDI Android passivo

Prima: il gestore MIDI esistente enumera e apre automaticamente una connessione, quindi non è un provider passivo. Dopo: provider indipendente usa la sola enumerazione Android e callback hot-plug/stato; non apre dispositivi o porte e non invia né riceve MIDI. Il pannello Advanced → MIDI Setup mostra dispositivi, tipo, conteggi, direzione e stato delle porte quando comunicato da Android; altrimenti lo stato è ignoto. Una porta visibile non prova la presenza o compatibilità PC1X.

**Confine:** `MainActivity` avvia ancora il gestore MIDI preesistente, che può aprire una connessione indipendentemente dal pannello. L'app nel suo complesso non è una modalità passiva; il pannello lo dichiara. Nessuna funzione MIDI precedente è stata rimossa.

## Verifica

- Commit sorgente: `24a64b4cca1297868414875e61e35833875f8e7d`.
- Test Python: 157 passati. Test JVM Android: 87 passati localmente, compresi fake inventario e fixture private locali non pubblicate.
- `testDebugUnitTest assembleDebug assembleDebugAndroidTest`: completati localmente; test Compose strumentali compilati, non eseguiti.
- CI Android e APK: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43651826489 completata con successo; artifact `pc1x-next-debug` disponibile.
- Nessun tablet, interfaccia fisica USB-MIDI o PC1X provati; nessuna prova grafica e nessuno screenshot. Nessuna trasmissione, ricezione, richiesta dump o scrittura hardware effettuata. Le etichette della porta sono fornite da Android; non vengono registrate su Git.
