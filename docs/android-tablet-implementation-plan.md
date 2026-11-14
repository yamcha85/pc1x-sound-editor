# PC1X per tablet Android — piano di implementazione

## Obiettivo e limiti

App autonoma, offline-first, tablet touch, inizialmente visualizzatore di dati sintetici. Il viewer Python è riferimento di comportamento di laboratorio, non prodotto finale. OS 1.01 è un allineamento candidato; OS 2.02 resta indipendente e sconosciuto. Etichette PC2 non provano il comportamento PC1X. Nessun MIDI, generazione di Program o modifica hardware nel primo prototipo.

## Scelta tecnologica

Kotlin + Jetpack Compose su Android: accesso nativo a Storage Access Framework, lifecycle e future API MIDI; UI adattiva touch e core Kotlin/JVM verificabile con test senza dispositivo. Compose richiede apprendimento e toolchain Android. Alternative: Flutter offre UI multipiattaforma ma introduce Dart e un bridge/plugin per MIDI; una web app riduce installazione ma accesso USB/MIDI e persistenza dipendono da browser e piattaforma. Nessuna alternativa è stata provata nel presente task; la scelta va rivalutata sul tablet reale. Definire versioni SDK, dipendenze e dispositivi supportati quando si avvia il progetto, non dichiararle già validate.

## Moduli e confini

| Modulo | Responsabilità | Confine |
|---|---|---|
| `core-model` | Program, layer ordinati, valori raw, stato delle evidenze e provenienza | Immutabile; nessuna dipendenza Android |
| `codec` | framing, unpacking e checksum osservati, risultati tipizzati ed errori | Solo lettura nel prototipo; nessun encoder esposto |
| `fields` | atlante versionato, offset, ampiezza, etichette e tier | Etichette condizionate da contesto esplicito; unknown resta raw |
| `storage` | SAF, copie private, backup e metadati locali | URI e stream; non sovrascrivere input; non caricare dati su rete |
| `history` | diff, undo/redo e revisioni | Solo progetto futuro; nessuna scrittura device implicita |
| `ui` | browser, layer, dettagli e stato di validazione | Compose adattivo, ViewModel e stato esplicito |
| `transport` | futura ricezione MIDI, disconnessione e permessi | Interfaccia separata; implementazione disabilitata nel prototipo |

In landscape, browser Program e layer a sinistra, dettaglio parametri a destra con intestazione evidenza e avvisi sempre visibili. In portrait, navigazione browser → layer → dettaglio con ritorno esplicito; tabelle diventano schede scorrevoli con offset, raw e provenienza. Controlli sufficientemente grandi per touch, descrizioni accessibili, ridimensionamento testo e stato caricamento/errore. Nessuna etichetta di esempio PC2 viene presentata come dato verificato sul dispositivo.

## Specifica neutrale del parser osservato

Allineare al comportamento di `viewer/model.py`, `tools/diff_program_sysex.py`, `tools/validate_pc1x_next_os101.py` e `tools/inspect_pc1x_program_layers.py`, trattando il risultato come euristica di ricerca, non validazione universale:

1. Modalità corpo esplicita: accettare solo 522, 754, 986 o 1218 byte; questa modalità non verifica un frame. Conteggio layer candidato = (lunghezza − 290) / 232, da 1 a 4. Base layer i zero-based = 290 + 232 × i; controllare gli intervalli prima di ogni lettura.
2. Modalità frame raw: esattamente un messaggio `F0 ... F7`, nessun byte di stato interno (payload 0..127); verificare prefisso `F0 07`, byte 3..7 `78 09 01 0A 01`, dimensione dichiarata a byte 9..11 in tre gruppi a 7 bit, nome ASCII stampabile non vuoto terminato da zero a partire da byte 13 e successivo form `01`. Rifiutare input vuoto, frame multipli, frammenti, dimensioni o intestazioni sconosciute.
3. La lunghezza packed attesa è ceil(bodyBytes × 8 / 7); individuare l'inizio dal fondo prima di checksum e F7, e richiedere che coincida col termine del prefisso. Decodificare il flusso di gruppi da 7 bit in ordine MSB-first in byte da 8 bit. Verificare numero di byte decodificati e bit residui a zero. Checksum osservato: somma dei byte packed modulo 128 uguale al byte prima di F7. Non estendere la regola a frame non osservati.
4. Per ogni campo dell'atlante esporre ID, offset relativo e assoluto nel corpo, byte raw, tier e label solo se giustificata. DSP2 richiede conferma esterna esplicita del contesto PC2 Algorithm 2 oltre al byte candidato coerente. I campioni Amp Pad sono PC2; 227 è byte condiviso, bit 0x04 sconosciuto. Nessuna inferenza automatica di compatibilità o significato audio.
5. Errori distinti: file non leggibile, framing, header/form, lunghezza, caratteri nome, byte MIDI, checksum e padding. Limitare la dimensione prima di allocare memoria; non modificare mai l'input.

## Vettori condivisi e criteri di parità

Generare deterministicamente in test i corpi sintetici di 522 e 1218 byte con pattern noti, offset 180/183/199/226/227 variati e campioni sconosciuti; generare frame di test con l'encoder **di test** Python `tests/test_pc1x_viewer.py`, mai come funzione prodotto. Salvare nel fixture soltanto dati sintetici e attesi: dimensione, checksum, SHA-256, numero layer, offset, raw e label/tier, con versione del generatore. Eseguire gli stessi fixture in Python e Kotlin e confrontare output normalizzato; includere frame multiplo, terminatore mancante, byte di stato interno, payload corto, checksum/padding errato, dimensione e form non supportati. La parità con Python non prova correttezza sul dispositivo. I fixture definitivi e i test Android sono lavoro successivo, non eseguiti qui.

## Sequenza di consegna

1. Prototipo offline con esempi sintetici incorporati; eventuale apertura documento SAF in sola lettura, nessun permesso MIDI o rete, nessun output SysEx. Test JVM del core e UI test su tablet/emulatore; controllare orientamenti, testo grande, navigazione touch e errori.
2. Test su backup originale solo se già disponibile e autorizzato: hash prima/dopo, niente file proprietari in Git; verifica indipendente con parser Python. Non confondere frame validato con suono funzionante.
3. Progettare ricezione USB-MIDI come componente separato: identificare modello tablet, versione Android, supporto USB host, adattatore e connessioni IN/OUT; verificare enumerazione, permesso, porte, disconnessione e ripristino su hardware reale. Ricevere passivamente non equivale a inviare richieste: ogni messaggio in uscita necessita autorizzazione specifica. Distinguere controlli live, dump e installazione Program; nessuno è implicito.
4. Editing offline futuro: snapshot originale immutabile, confronto leggibile, undo, backup e test roundtrip con valori effettivamente documentati. Prima di trasmettere: procedura di backup/rollback verificata, documentazione dei rischi e autorizzazione esplicita separata. Nessun flash firmware. Verificare OS 1.01 e 2.02 separatamente e non promettere Bluetooth.

## Stato

Documento di progetto. Nessuna app Android, build, APK, prova MIDI o verifica su tablet è stata eseguita nell'ambito di questo task.
