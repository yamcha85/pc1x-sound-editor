# PC1X-019 — matrice di evidenza e allowlist contestuale per editing offline Android

**Priorità 1, esecutore PC1X Next.** Obiettivo: sbloccare PC1X-018 con evidenza, non con supposizioni. Non richiede hardware, non invia MIDI/SysEx, non esporta Program.

## Analisi obbligatoria

1. Leggere AGENTS.md, docs/android-tablet-target.md, coordination/PROTOCOL.md, review PC1X-018, `ExperimentalSolarLeadDraft`, `ResearchRestoreGuard`, `ResearchProgramCodec`, atlante `schemas/` e rapporti dei test PC1X/PC2.
2. Costruire una tabella per **ciascun campo candidato**: nome, contesto (Program, layer, algoritmo, OS, modello), offset unpacked e packed distinti, maschera/endianness, valore prima/dopo, range, guardia hash/original bytes, origine evidenza `DEVICE_PC1X`/`EDITOR_PC2`/`STAT_PC2`/synthetic, livello di confidenza, ambiguità e prova mancante.
3. Identificare solo campi con evidenza PC1X sufficientemente circoscritta per una allowlist **per file/contesto**; non proporre allowlist universale sulla base del PC2 Manager. Se nessun campo soddisfa i criteri, documentare esplicitamente **allowlist vuota** e condizioni per ottenere prove, senza abilitare editing.
4. Produrre una specifica testabile per futura patch offline: input immutable, guardie esatte, validazione range, pack/unpack, checksum, diff raw, rollback bit-identico e rifiuto di file/OS non riconosciuti. Il bit +227/0x04, algoritmi non dimostrati e qualsiasi offset non sicuro restano read-only.
5. Controllare l'attuale UI preview: non presentare stringhe di checksum hardcoded come misura generale; proporre o implementare piccola correzione solo se supportata da test. Non estendere l'interfaccia Windows.
6. Se esistono vettori **sintetici** con cui testare guardie e roundtrip senza abilitare editing reale, aggiungere test JVM mirati. Evitare duplicazioni e non includere dump proprietari in Git.

## Deliverable e review

- `docs/android-edit-allowlist-evidence.md` con matrice, provenienza e condizioni di sblocco.
- `coordination/results/PC1X-019/REPORT.md` e `manifest.json`, con commit e test realmente eseguiti.
- Eventuali test/patch in `android/` solo se verificabili in CI; distinguere test sintetici da PC1X hardware.
- La review può accettare **un'analisi rigorosa con allowlist vuota**; questo NON autorizza a marcare PC1X-018 accepted né a trasmettere MIDI o modificare file reali.
