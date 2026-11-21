# PC1X-050 — import e backup originale solo locale

- L'import SAF accetta la forma SysEx osservata, massimo 1.500 byte, con controlli frame/nome/lunghezza/checksum/padding; gli errori SAF e i frame non validi hanno messaggi comprensibili.
- Azione `SAVE LOCAL BACKUP` appare solo dopo import valido. `OfflineEditSession` fornisce una copia difensiva dell'originale, mai del draft. L'utente sceglie la destinazione SAF.
- Envelope `pc1x-local-program-backup/1` documentato in `docs/local-program-backup-v1.md`: nome dal frame, SHA-256, frame originale in hex, origine/destinazione UNKNOWN, modello/OS UNKNOWN. È archivio locale, non Program modificato né SysEx installabile.
- Parser rifiuta chiavi duplicate, schema/campi non supportati, frame invalido, eccesso di lunghezza, checksum/padding, hash/nome non corrispondenti. Il preflight evidenzia modello/OS incompatibile o sconosciuto e dichiara sempre restore non disponibile.
- Test JVM sintetici: roundtrip byte-identico, hash, schema errato, duplicate keys, checksum errato anche con SHA coerente, hex/size invalido, campi extra, mismatch PC2/OS2.02 e immutabilità.

Unit test JVM eseguiti in `:app:testDebugUnitTest`; i test `LocalProgramBackup` verificano roundtrip sintetico, immutabilità e casi negativi del parser. Il primo smoke sul tablet copre l'app read-only; il flusso picker SAF di import→backup non è stato cliccato end-to-end sul dispositivo, quindi non dichiariamo un test SAF reale. Per questo la feature resta un archivio locale e preflight, non un ripristino installabile.

Nessun dump reale nel repository, nessun test hardware, MIDI TX o firmware.
