# PC1X-027 — diagnostica osservativa RX

| Prima | Dopo |
|---|---|
| Inventario e opt-in RX separati, senza pannello di contatori sessione | Pannello in Advanced → MIDI Setup per stato offline, permesso USB diretto in attesa, connessione, porta pronta, disconnessione, rifiuto ed errore; nome dispositivo Android, trasporto e porta RX |
| Nessun conteggio sintetico dedicato | Contatori in memoria saturati a 1.000.000 per categoria; reset locale senza apertura porte o invio |
| Callback RX condiviso, logcat RX conteneva payload | Callback legati alla generazione della connessione, contatore ignora generazioni obsolete; rimossi logcat raw RX e pacchetti USB RX. Il monitor preesistente conserva ancora fino a 300 eventi raw in memoria e il Vault esistente può salvare una cattura esplicitamente richiesta dall'utente |

La proiezione UI e il contatore non hanno accesso al trasporto; nessun secondo manager, auto-connect, richiesta o invio è introdotto. La segnalazione di permesso in attesa proviene dal fallback USB diretto; gli altri stati sono derivati dal gate esistente e dallo stato Android MIDI. Conteggi di messaggi completi prodotti dal parser, non misure della qualità o compatibilità del dispositivo. Gli stati e le prove indicano solo comportamento software Android (`ANDROID_MIDI_RX`), non verifica `DEVICE_PC1X`. I contatori restano in memoria finché il processo è attivo e sono azzerabili.

## Verifica

- Commit sorgente `06c2799887556dc08ad681806790340700dbe999`.
- Test Python: 166 passati, compresi guardie statiche assenza operazioni trasporto nel pannello e assenza logcat raw RX. Test JVM Android: 102 passati, zero saltati con fixture private locali non pubblicate. Test sintetici coprono saturazione, reset, concorrenza, token obsoleti e proiezione stati; i test preesistenti coprono il gate e doppio opt-in.
- `testDebugUnitTest assembleDebug assembleDebugAndroidTest` completato. Test Compose strumentale compilato ma non eseguito.
- CI Android: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43670650483 successo; artifact `pc1x-next-debug` disponibile.
- Nessuna prova su tablet, USB o PC1X, nessun MIDI/SysEx inviato o ricevuto durante il lavoro, nessuno screenshot. Le verifiche di race e mocking Android richieste da PC1X-024 rimangono aperte; i test sintetici del contatore non le risolvono. PC1X-018 resta bloccato.
