# PC1X-016 — Import Android offline read-only via Storage Access Framework

**Priorità 1 · dipende da PC1X-013 accepted.** Lavoro indipendente da emulatore, hardware e GUI PC2 Manager. Destinazione finale: tablet Android.

## Obiettivo

Permettere all'app Android di scegliere **localmente** un singolo file Program/SysEx tramite Android Storage Access Framework (ACTION_OPEN_DOCUMENT, content URI), leggerlo in memoria in modalità **sola lettura**, validarlo rigorosamente e visualizzarne Program/layer/campi raw. Nessuna trasmissione MIDI, nessun encoder e nessuna scrittura del file.

## Attività

1. Estrarre un repository di import con funzione pura `ByteArray -> ViewerState` basata su `ReadOnlyCodec.frame` (non `body` direttamente per file esterni), e separare l'adapter SAF dalla logica di parsing.
2. Implementare selezione locale con launcher Compose ActivityResultContracts.OpenDocument e permesso di lettura. Nessun permesso di scrittura, nessun accesso di rete, nessun auto-import di directory. Non memorizzare o inviare bytes del file.
3. Limitare esplicitamente la dimensione letta e rifiutare stream sovradimensionati, file troncati, header, checksum, padding o lunghezza non validi; gestire IOException/SecurityException senza crash, stato errore e reset. Non eseguire parsing parziale come valido.
4. Esporre chiaramente `EXPERIMENTAL/READ ONLY` e compatibilità non verificata su PC1X OS 1.01/2.02; mostrare solo valori raw e provenance, senza inferire nomi DSP non dimostrati.
5. Test JVM puri con fixture **sintetiche** valide/invalide (header, size, checksum, padding, truncation, oversize, caratteri nome) e regressione `ReadOnlyCodec`. Test adapter Android compilabili, eventuali test strumentali dichiarati non eseguiti se non c'è emulatore/tablet.
6. Documentare che SAF è selezione di file locali, NON acquisizione diretta via MIDI dalla tastiera; un file Program reale non è automaticamente compatibile solo perché il parser accetta i test sintetici.

## Accettazione

- Core di import testato con vettori sintetici e CI verde, parsing rigoroso e limiti di memoria.
- Interfaccia Android compilata con selettore SAF e messaggi di errore leggibili; se non disponibile un dispositivo, distinguere chiaramente compilazione da UX verificata.
- Report, manifest e prove in `coordination/results/PC1X-016/`; nessun file SysEx proprietario versionato, nessuna scrittura MIDI/PC1X.
- L'eventuale accettazione riguarderà solo implementazione e test offline; QA touch e prova su backup reale restano PC1X-014/008.
