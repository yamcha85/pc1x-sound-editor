# PC1X — bacheca condivisa, aggiornata 14 novembre 2026

Gli stati ufficiali sono in [queue.json](queue.json). **Submitted** significa consegnato dall'esecutore; **accepted** significa che il coordinatore ha accettato il rapporto con limiti specifici, non che la funzione PC1X sia già validata.

| Task | Esito / obiettivo | Stato |
|---|---|---|
| [PC1X-001](results/PC1X-001/REPORT.md) | Bit `0x04` ancora sconosciuto; esito parziale documentato | accepted (partial) |
| [PC1X-002](results/PC1X-002/REPORT.md) | DSP2 SHAPER/DIST, rel199 hex13/14 in Algorithm2 | accepted |
| [PC1X-003](results/PC1X-003/REPORT.md) | DSP1 PARA MID hex33; rollback non identico | accepted |
| [PC1X-004](tasks/PC1X-004-readonly-viewer.md) | Applicazione PC1X viewer read-only | pending · priorità 1 |
| [PC1X-005](tasks/PC1X-005-amp-pad.md) | Pad Amp 0/6dB con reset | pending · priorità 2 |
| [PC1X-006](tasks/PC1X-006-dsp2-sideeffects.md) | DSP2, Clipping e side effect | pending · priorità 3 |

**Per l'esecutore:** aprire `AGENTS.md`, fare fetch/pull, leggere `coordination/queue.json`, svolgere i task pending nell'ordine indicato e depositare `results/<ID>/REPORT.md` e `manifest.json`. Niente invio SysEx o flash sulla PC1X. La chat dell'utente non serve per trasferire i file.
