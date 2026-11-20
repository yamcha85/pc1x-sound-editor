# PC1X-024 — avvio Android sicuro: MIDI disconnesso per default

**Priorità 1 · stato corrente in queue.json · dipendenze PC1X-023 e PC1X-017.** Consegna storica: consultare review e coda prima di riprendere.

## Motivazione
PC1X-023 ha introdotto un inventario passivo indipendente, ma `MainActivity` avvia ancora il gestore MIDI preesistente, che può aprire automaticamente porte/connessioni. La presenza di un pannello passivo non garantisce che l'intera app sia priva di side effect.

## Obiettivo
Consentire un vero avvio **offline/passivo per default** della app tablet, mantenendo navigazione, libreria, import SAF, diff e inventario passivo funzionanti senza chiamare i metodi di apertura porte MIDI. Le connessioni MIDI esistenti devono diventare **esplicitamente opt-in**, separate da semplice visualizzazione della diagnostica.

## Criteri di accettazione
1. Analizzare `MainActivity`, `Pc1xController`, `AndroidMidiManager` e `DirectUsbMidi`: elencare precisamente gli effetti collaterali di avvio, `start()`, selezione automatica, reconnect, lifecycle e hot-plug.
2. Modificare l'inizializzazione affinché l'avvio app, la visualizzazione della sezione MIDI Setup e il refresh dell'inventario **non** aprano device/porte, non richiedano permessi USB non necessari, non trasmettano messaggi.
3. Aggiungere un controllo UI chiaramente etichettato per abilitare **solo la connessione** su esplicita scelta dell'utente; non collegarlo automaticamente a send, restore, patch, SysEx o richieste di dump. Non abilitare alcuna trasmissione per il solo fatto di attivare il nuovo controllo.
4. Conservare, senza rimuoverle, le funzionalità MIDI precedenti per successiva valutazione autorizzata; non effettuare test con PC1X fisica e non eseguire `send()`, `sendResearchSysEx()`, flash o scritture.
5. Test JVM/fake su cold-start, hot-plug, stop/restart e permessi negati: **zero chiamate** a `openDevice`, `openInputPort`, `openOutputPort` prima dell'opt-in. Test strumentali compilati e CI Android verde; test su tablet solo se disponibile e autorizzato.
6. Report e manifest con differenze di comportamento prima/dopo, limiti e prova verificabile; distinguere apertura connessione da ricezione passiva, da MIDI outbound e da compatibilità PC1X.

## Non incluso
Nessun invio MIDI/SysEx, lettura su richiesta, test hardware PC1X, scrittura Program o verifica OS. Le verifiche reali restano una fase separata con autorizzazione specifica.
