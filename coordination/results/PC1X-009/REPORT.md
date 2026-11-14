# PC1X-009 — confronto algoritmi: parziale, bloccato

È stato ricalcolato indipendentemente il confronto tra i file locali dell'esperimento PC1X-002, senza modificarli: `research/pc2-dsp-abc-2026-11-13/A1.pc2` e `tmp/pc2-wine-sandbox/p002-base.pc2`. Entrambi misurano 82752 byte; gli SHA-256 coincidono con il manifest PC1X-002. Il confronto completo trova esattamente tre differenze:

| Offset file | Relativo layer | A1 → base |
|---:|---:|---|
| 50748 | 180 | 01 → 02 |
| 50751 | 183 | 02 → 0F |
| 50795 | 227 | 05 → 07 |

Gli screenshot e il rapporto PC1X-002 documentano rispettivamente `PITCH → 2POLE LOWPASS → AMP` per Algorithm 1 e `PITCH → LOPASS → SHAPER → AMP` per Algorithm 2. Il ricalcolo conferma i byte, non ripete la prova GUI né dimostra il comportamento PC1X. Raw180 non è un ID universale dimostrato.

Il container PC2 Manager risulta attivo con rete `none` e una finestra Wine sulla display virtuale :118. Tale finestra non è raggiungibile dal controllo desktop Windows disponibile. La cattura del viewer Windows restituisce `IGraphicsCaptureItemInterop.CreateForMonitor failed (0x80070057)`; non si è potuto ripetere interattivamente la sequenza o verificare la presenza di Algorithm 3, salvare/riaprire un nuovo campione o provare il rollback dell'algoritmo. Algorithm 3 rimane **non verificato**, non assente. Non sono state inviate informazioni alla PC1X né modificati firmware o byte sconosciuti.

Per completare occorre accesso interattivo affidabile alla finestra PC2 Manager isolata e ripetere il protocollo del task partendo da A1, includendo salvataggi, riaperture, diff e ripristino. I file originali restano locali.
