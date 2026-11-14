# PC1X-008 — Audit read-only di backup PC1X OS1.01

**Priorità 2** · Nessuna modifica su tastiera, nessuna riproduzione audio o trasmissione MIDI/SysEx.

## Scopo
Verificare il viewer/decoder su **un backup originale già esistente e autorizzato** della PC1X OS dichiarato 1.01, senza spedire file binari al repository. Se tali backup non sono disponibili, non inventare dati né crearne usando hardware: registra il limite e svolgi la parte di test sintetico.

1. Individua in locale un backup originale già presente e autorizzato oppure dichiarane esplicitamente l'assenza; non cercare dati personali.
2. Solo se disponibile, utilizza la funzione di lettura locale per controllare framing, nome, checksum, lunghezza 522/754/986/1218, numero layer e output raw dei 55/56 campi candidati. Nessuna scrittura sul file input; registra SHA-256 prima/dopo.
3. Esegui una controverifica usando parser legacy `tools/validate_pc1x_next_os101.py` e `tools/inspect_pc1x_program_layers.py`, segnalando differenze invece di assumere correttezza.
4. Non pubblicare l'originale SysEx né un dump integrale. Consegna soltanto metadati di struttura, hash, risultati e numero di controlli passati; non includere seriali, nomi privati o materiale originale.
5. Esegui regressioni sintetiche per payload corto, frammentato, checksum invalido, frame multiplo e codici non noti. OS 2.02 rimane non provato.

## Deliverable
`coordination/results/PC1X-008/REPORT.md`, `manifest.json`, test aggiunti e nessun file proprietario. Se manca il backup, stato `blocked` con motivo, ma documenta test sintetici utilizzabili. Non avviare una nuova sessione hardware per superare il blocco.
