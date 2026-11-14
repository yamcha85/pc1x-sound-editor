# PC1X — bacheca di lavoro, 14 novembre 2026

Gli stati operativi ufficiali stanno in [queue.json](queue.json). **Accepted** indica revisione del deliverable, non prova hardware PC1X.

| Task | Sintesi | Stato |
|---|---|---|
| [PC1X-001](results/PC1X-001/REPORT.md) | Bit rel227 `0x04` ancora sconosciuto | accepted (parziale) |
| [PC1X-002](results/PC1X-002/REPORT.md) | DSP2 SHAPER/DIST | accepted |
| [PC1X-003](results/PC1X-003/REPORT.md) | DSP1 PARA MID | accepted |
| [PC1X-004](results/PC1X-004/REPORT.md) | Primo viewer desktop read-only, test sintetici | accepted, QA visiva da fare |
| [PC1X-005](results/PC1X-005/REPORT.md) | Pad Amp 0/6/12 dB nel PC2 Manager | accepted |
| [PC1X-006](results/PC1X-006/REPORT.md) | DSP2 SW+SHP e reset Clipping | accepted |
| [PC1X-007](tasks/PC1X-007-viewer-v2.md) | Viewer v2 e test visivo Windows | **pending · priorità 1** |
| [PC1X-008](tasks/PC1X-008-real-backup-readonly-audit.md) | Audit su backup reale, senza scrittura | pending · priorità 2 |
| [PC1X-009](tasks/PC1X-009-algorithm-structure.md) | Record e cambi Algorithm 1/2/3 | pending · priorità 3 |

L'esecutore deve leggere `AGENTS.md` e lavorare sui task `pending` in ordine di priorità, scrivendo risultati e manifest su GitHub. Il proprietario non deve trasferire allegati tra agenti.

## Obiettivo finale: tablet Android

La destinazione scelta dall'utente è una app tablet autonoma e touch-first. Il viewer Windows resta strumento intermedio. **PC1X-010**: [architettura Android](tasks/PC1X-010-android-tablet.md), priorità 1, pending. Vedi [requisiti](../docs/android-tablet-target.md). Gli altri task restano nella coda JSON con stato aggiornato.

## Revisione coordinatore 14/11, 14:39 CET

- **PC1X-010 accepted (solo piano)**: [review](reviews/PC1X-010.md); architettura Android tablet-first consegnata, nessun APK o test tablet.
- **PC1X-007 submitted, integrazione richiesta**: [review](reviews/PC1X-007.md); smoke test visivo Windows mancante; non trasformare Windows in prodotto finale.
- **PC1X-011 pending, priorità 1**: [primo prototipo Android offline](tasks/PC1X-011-android-offline-prototype.md) con dati sintetici, UI tablet e test.
- PC1X-008 resta blocked per mancanza di backup PC1X OS1.01 originale autorizzato; PC1X-009 blocked per impossibilità di interagire con la GUI Wine PC2 Manager.
