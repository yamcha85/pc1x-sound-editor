# Protocollo futuro: osservazione MIDI RX Android ↔ PC1X

**Stato: piano non eseguito.** Ogni sessione reale, anche su sola interfaccia/tablet, richiede autorizzazione specifica e una finestra dedicata concordata con l'utente. PC1X-024 conserva questioni aperte sulle race del trasporto: una build/CI verde non le risolve e non equivale ad autorizzazione o sicurezza hardware. Non collegare né usare hardware per eseguire questo protocollo preparatorio.

## Ambiti di evidenza

- `ANDROID_MIDI_RX`: ciò che Android e il pannello riportano su interfaccia, porta e conteggi; non identifica da solo la sorgente fisica.
- `DEVICE_PC1X`: associazione alla PC1X effettiva, sostenuta da osservazioni indipendenti sul collegamento e provenienza dell'evento. Non dedurre tale associazione da un nome USB, un contatore o una prova sintetica. Un evento ricevuto non dimostra fedeltà completa, editing, audio, versione OS o compatibilità generale.

## Matrice da compilare per ciascuna sessione autorizzata

| Fattore | Registrare nel report redatto |
|---|---|
| Tablet e Android | Modello commerciale e versione OS, senza seriale, account, nome proprietario o identificativi di rete |
| Interfaccia | Modello commerciale, modalità USB host (sì/no/ignoto), trasporto Android MIDI o USB diretto |
| PC1X | Firmware dichiarato 1.01, 2.02, altro o ignoto; non inferirlo dall'app |
| Direzione | PC1X MIDI OUT → ingresso MIDI IN dell'interfaccia; numero porta RX Android, se noto |
| Consenso | Autorizzazione specifica della sessione e opt-in RX separato, entrambi espliciti |
| Operazioni | Preflight, permesso negato, connessione, disconnessione, hotplug, background/foreground, riconnessione e osservazione RX; registrare ogni stato |
| Dato hardware | Eventuale osservazione `DEVICE_PC1X` distinta; `not_tested` in assenza di evidenza |

## Checklist operativa per futura sessione autorizzata

1. Concordare ambito, presenza dell'utente e momento, identificare l'APK sorgente, verificare che il tablet non sia in uso e controllare ADB solo se necessario. Nessuna installazione, collegamento o interazione prima dell'autorizzazione.
2. Preflight: confermare percorso RX, accesso di sola ricezione e blocco TX, nessun comando automatico, nessun rischio operativo irrisolto. PC1X-024 richiede ancora test runtime; fermarsi se la sicurezza del percorso non è dimostrabile nella configurazione scelta.
3. Solo dopo autorizzazione esplicita, osservare l'inventario passivo e, se previsto separatamente, l'opt-in di ricezione. Annotare dispositivo, direzione, stato, porte e permessi senza copiare payload. La negazione del permesso può essere verificata solo se inclusa nel consenso della sessione.
4. Solo se espressamente autorizzati e in condizioni sicure, osservare gli scenari connessione/disconnessione, hotplug e passaggio background/foreground; verificare che eventuale riconnessione rispetti il consenso. Non provocare o chiedere trasmissioni di note, CC, Program Change o SysEx. Un eventuale evento spontaneo osservato non è automaticamente attribuibile a PC1X.
5. Interrompere immediatamente per richiesta dell'utente, uso del tablet, richiesta di TX o dump, permesso inatteso, porta TX abilitata, errore, comportamento non previsto, rischio di scrittura/flash o impossibilità di distinguere il percorso. Nessuna prova di flash, scrittura, patch o modifica Program.
6. Conservare eventuali screenshot soltanto localmente, dopo redazione e revisione umana; il report contiene solo metadati, categorie e hash, non percorsi privati, payload, dump, seriali o dati personali. Non pubblicare screenshot senza autorizzazione specifica.

## Report e validazione offline

Usare `schemas/android-pc1x-rx-evidence-v1.schema.json` e l'esempio **esclusivamente sintetico** `tests/fixtures/android-pc1x-rx-synthetic.json`. Eseguire:

```text
python tools/validate_android_pc1x_rx_evidence.py report.json
python -m unittest discover -s tests -p test_android_pc1x_rx_evidence.py
```

Il validatore standard-library applica vincoli strutturali e controlli aggiuntivi non espressi interamente nello schema: matrice minima, provenienza per sessione, autorizzazione e opt-in, riferimenti validi, evidenza per ogni `passed`, coerenza tra connessione/ricezione Android e affermazione `DEVICE_PC1X`, e divieto di TX/scrittura/flash. La versione 1 accetta solo metadati, non percorsi o file immagine; `local_only` è un'attestazione, non un caricamento. Le etichette commerciali hanno formato limitato e filtri per identificativi comuni; la revisione umana resta necessaria perché non esiste una garanzia automatica di assenza di dati personali. Il digest di uno screenshot non verifica la sua redazione o autenticità.

Un report sintatticamente valido è soltanto coerente con queste regole: non dimostra che una prova sia avvenuta, che l'operatore abbia il consenso o che l'hardware funzioni. `passed` richiede riferimenti a evidenze della stessa sessione, ma verificare fonti e screenshot richiede revisione indipendente. Questa preparazione non sblocca PC1X-014 o PC1X-024 e non certifica OS 1.01/2.02.
