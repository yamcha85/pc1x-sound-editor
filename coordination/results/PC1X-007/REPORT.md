# PC1X-007 — Viewer v2

Il viewer usa l'atlante v0.14 e mostra Amp Pad 00/01/02 come campioni dell'editor PC2 (0/6/12 dB), conservando raw, offset e tier. DSP2 1B mostra SW+SHP soltanto con contesto Algorithm 2 confermato esplicitamente e byte candidato coerente. Codici ignoti restano senza etichetta. Il byte 227 e il bit 0x04 restano non decodificati. Queste osservazioni non dimostrano comportamento sulla PC1X.

`start-viewer.bat` avvia il viewer Windows con Python 3 e Tkinter, segnalando la mancanza di Python o Tkinter. Non sono state aggiunte funzioni MIDI, firmware o scrittura di Program. Nessun file proprietario pubblicato.

## Verifica

- `python -m unittest discover -s tests`: 152 test superati con Capstone 5.0.9 installato in una directory temporanea di dipendenze. Senza Capstone la suite ha un errore nel test preesistente di disassemblaggio.
- Nuovi test sintetici coprono Pad noto/ignoto, SW+SHP, contesto confermato e non confermato, e codice DSP2 ignoto. Gli esistenti controllano input immutato, input malformati e dipendenze MIDI/rete.
- La finestra Windows è stata avviata, ma il controllo del computer ha restituito `GetCursorPos failed: Accesso negato (0x80070005)`. Navigazione layer, scroll, leggibilità e screenshot non sono stati verificati visivamente. Il criterio di verifica visiva resta aperto.
- Nessun test hardware o audio PC1X, nessun backup reale impiegato.
