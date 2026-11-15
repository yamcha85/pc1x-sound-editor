# C-PC1X-009 — matrice di promozione read-only → editing verificato

**Esito:** completato come audit documentale conservativo; nessun campo promosso.

## Artefatto
- [Matrice di promozione](../../../evidence/pc1x-editability-promotion-matrix-v1.json): 56 record con ID stabile, provenienza, stato read-only e 10 gate obbligatori.
- Fonte: `evidence/pc1x-edit-allowlist-matrix-v0.14.json` (56 candidati; `general_android_write_allowlist=[]`).
- I gate includono identità/contesto, OS, layer/algoritmo, dominio typed, maschera/endian, roundtrip codec, effetto semantico PC1X, conservazione bit vicini, rollback e consenso specifico per prove fisiche.
- Tutti i gate rimangono `not_independently_proven` nel nuovo registro: **non significa che non esistano osservazioni PC2 o due echo PC1X OS1.01 riportati**, ma che nessun campo ha oggi un fascicolo completo e verificato per la promozione alla scrittura generale. I report isolati non equivalgono a range, semantica o maschere universalmente verificate.

## Controlli effettuati
- Costruzione meccanica dai 56 ID dell'evidence matrix: 56 record, 56 ID di partenza, nessun permesso di editing impostato, 10 gate per record; controllo in memoria dell'assenza di permessi e dello stato dei gate.
- File pubblicato nel commit [ce096d2](https://github.com/yamcha85/kurzweil-pc1x-research/commit/ce096d2d7032c322848f355c9b882f45282a724e).
- Non eseguiti test Gradle, codec su dump originali, PC2 Manager, hardware PC1X, MIDI/SysEx, audio o write/restore. Non alterata la allowlist originale.

## Regola di promozione
Promuovere solo per combinazione esplicita modello/OS/formato/Program/layer/algoritmo, con maschera, range, precondizioni, roundtrip e rollback riproducibili, prova semantica su PC1X e consenso specifico per le operazioni fisiche. Ogni gate mancante blocca l'edit, la serializzazione installabile e l'export per la tastiera. Un'eventuale patch AI esterna resta dry-run.

## Follow-up
PC1X-039 può usare questa matrice per documentare le lacune senza duplicare esperimenti PC2; PC1X-036 deve mostrare anche i campi bloccati con motivazione. PC1X-037 deve fallire in modo sicuro in assenza di evidenze. Non creare MCP o generazione artistica nell'app.
