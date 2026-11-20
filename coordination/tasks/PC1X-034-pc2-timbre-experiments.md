# PC1X-034 — A/B offline dei controlli che determinano il timbro

**Owner esclusivo PC1X Next/Codex · Priorità 1 · dipende da PC1X-033.**
Questo task esige **accesso locale alla GUI PC2 Manager** e salvataggi/diff dei soli file di prova autorizzati; il coordinatore non ha controllo di quel desktop.

Se GUI accessibile: scegliere **3–5** fra keymap, filtro/risposta, DSP1/DSP2, Amp envelopes, LFO, routing di modulazione e FX con il massimo valore per la copertura dei parametri. Per ogni parametro: fissare Program/algoritmo/layer/Natural/OS, hash base, modifica di **un solo valore**, salvataggio, riapertura, hash/diff byte/bit, eventuali side effects, rollback e verifica identità. Campionare punti adeguati a capire gamma/scala, senza estrapolare range completi da 2–3 campioni.

Se non è possibile aprire la GUI, riportare il blocco reale e la modalità di accesso mancante; non simulare screenshot o cambi. **Non toccare hardware PC1X né inviare MIDI/SysEx**, non forzare patch su bit ignoti o pubblicare file proprietari. Separare sempre EDITOR_PC2, STAT_PC2 e DEVICE_PC1X.

Consegna report `coordination/results/PC1X-034/{REPORT.md,manifest.json}`, tabella con contesti, valori A/B, hash, evidenze e risultati utilizzabili per il registro parametrico e le schede di evidenza. Lo stato resta `blocked` motivato se l'esperimento è realmente impossibile.
