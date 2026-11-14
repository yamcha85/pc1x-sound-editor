# PC1X-021 — risultati del coordinatore

Implementato `ResearchProgramDiff` per il progetto Android canonico, con riuso del parser `ResearchProgramCodec` (stessa validazione SysEx, senza un secondo codec). Calcola differenze raw dell'intero decoded body e riferimenti candidati a layer/offset relativo, SHA-256 dei frame e guardia sull'identità del prefisso Program. Due input non validi o appartenenti a oggetti diversi sono rifiutati.

Test JVM su dati **interamente sintetici**: Program a 1–4 layer, four-byte changes nel corpo (prefisso e layer 1/2), immutabilità, hash, header/nome cambiato, body size differente e checksum errato.

Nessuna UI di confronto, nessuna serializzazione di Program, nessun export, nessuna trasmissione MIDI o prova con PC1X reale. CI Android sul commit da verificare prima di approvazione. Ulteriori dettagli in [spec](../../../docs/android-program-diff-readonly.md). PC1X-018 resta bloccato.
