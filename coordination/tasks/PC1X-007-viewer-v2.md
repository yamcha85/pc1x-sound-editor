# PC1X-007 — Viewer v2: UX Windows e campi v0.14

**Priorità 1** · Basato su viewer `PC1X-004` già esistente · **non implementare funzioni MIDI/firmware/scrittura Program**.

## Obiettivo
Rendere effettivamente usabile il prototipo su Windows e aggiornare i campi PC2 oggi noti. Non rifare da zero l'app: aggiorna `viewer/model.py`, `viewer/app.py`, test e guida.

1. Importare dal nuovo atlante [v0.14](../../schemas/pc1x-layer-field-atlas-v0.14.json) il campo **Amp Pad** relativo **226**, indicando i tre campioni PC2 00/01/02 (0/6/12 dB) **solo come esempi PC2**, non come comportamento PC1X accertato.
2. Esporre **DSP2 SW+SHP raw 1B** con le limitazioni del contesto Algorithm2, insieme a SHAPER 13 / DIST 14; non assegnare nomi a codici non campionati.
3. Conservare sempre byte raw, offset per layer, livello di evidenza e avvisi. Il byte relativo 227 non deve ricevere un'interpretazione universalmente definita; il bit 0x04 resta ignoto.
4. Eseguire **smoke test visivo vero** con finestra aperta su Windows (non soltanto nascosta), verificare navigazione dei layer, scroll, controlli, leggibilità e screenshot dell'interfaccia (solo dati **sintetici**, senza dump proprietari). Se impossibile, documentare chiaramente, non dire che è verificato.
5. Aggiungere avvio semplice Windows (es. `start-viewer.bat` nella radice, senza installazione invasiva), messaggi d'errore per Python/Tkinter mancanti e guida. Non chiedere privilegi amministratore e non contattare reti.
6. Test di sicurezza: input immutati, nessun SysEx in uscita, esportazione solo JSON; test nuovo campo, DSP2 e codici ignoti; suite completa `python -m unittest discover -s tests`.
7. Se disponibili dati OS 1.01 **autorizzati** per lettura, non incorporarli nel repository; prova con dati sintetici sempre obbligatoria.

## Deliverable
Aggiorna viewer, documentazione, test, screenshot di soli dati sintetici, `coordination/results/PC1X-007/REPORT.md` e `manifest.json`. Non distribuire ROM/firmware/dump/`.syx`, non usare `git add -f`. Nessuna trasmissione alla tastiera.

**Criterio:** viewer lanciabile da Windows, navigabile realmente, campi v0.14 corretti, nessuna scrittura su PC1X.
