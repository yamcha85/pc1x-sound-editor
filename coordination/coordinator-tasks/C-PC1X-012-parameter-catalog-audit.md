# C-PC1X-012 — Audit semantico e copertura catalogo parametri PC1X

**Owner esclusivo:** ChatGPT coordinatore. **Missione:** docs/SOUND-DESIGN-MISSION.md v3.

## Scopo
Confrontare registro dei 56 candidati, matrice di promozione e prove documentali disponibili. Produrre una matrice di copertura per famiglie Program/layer/keymap, DSP/filtri, inviluppi, LFO/modulazioni, Amp, FX, controller e dipendenze, distinguendo esplicitamente: documentato PC1X, osservato PC2, inferito, ignoto, accessibilità read-only/edit offline/write reale, OS e contesto algoritmo. Identificare lacune concrete e priorità per PC1X-039 senza duplicarne l'implementazione Android.

## Deliverable
- Report in coordination/coordinator-results/C-PC1X-012/REPORT.md con fonti/percorsi e conteggi riproducibili.
- Controllo statico o schema di copertura che fallisca in modo sicuro su campi senza provenienza o promozioni non giustificate.
- Raccomandazioni per Codex, senza assumere compatibilità PC2/PC1X o OS2.02/OS1.01.

## Vincoli
Nessuna modifica Android (PC1X-036/037/038), nessun MCP, nessun MIDI, nessuna scrittura Program, nessun test hardware. Allowlist iniziale 0/56, aggiornabile solo con evidenze e autorizzazione appropriate.
