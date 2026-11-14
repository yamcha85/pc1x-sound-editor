# PC1X-004 — visualizzatore desktop read-only

Consegnati `viewer/app.py`, `viewer/model.py`, `tests/test_pc1x_viewer.py` e `docs/pc1x-viewer-readonly.md`. Avvio Windows: `python viewer/app.py` dalla radice del repository con Python 3 e Tkinter. Nessuna uscita MIDI o operazione di scrittura di Program/SysEx; l'esportazione è soltanto un report JSON e rifiuta di sovrascrivere l'input.

Il modello riutilizza il parser SysEx e il decodificatore esistenti, il lettore di layer e l'atlante v0.13. Accetta un singolo frame raw con l'header Program, la dimensione, il form e il checksum osservati; verifica il framing e i bit residui. I risultati sono euristici rispetto al formato osservato, non dimostrano compatibilità del Program con lo strumento. Per corpi sintetici 522/754/986/1218 byte la modalità separata indica esplicitamente che non esiste validazione di un frame. Nome e checksum sono esposti solo nella modalità appropriata.

Le etichette DSP1 sono campioni PC2. Le etichette DSP2 sono mostrate solo quando il contesto PC2 Algorithm 2 è confermato esplicitamente dall'utente e il campo candidato è coerente; il byte da solo non conferma il contesto. Il byte 227 resta raw e il bit `0x04` non riceve un significato. Viene mostrato che OS 1.01 è soltanto un allineamento candidato e OS 2.02 non è verificato.

## Verifiche

- `python -m unittest discover -s tests`: **148 test OK**, inclusi dati sintetici a 1 e 4 layer, offset, codici noti/ignoti, header e checksum errati, frame multipli, troncamento, dimensione errata e file inesistente. Il test verifica che l'input rimanga identico e che il viewer non importi librerie MIDI/rete comuni.
- Smoke test Tkinter su Windows con finestra temporaneamente nascosta: caricamento di un corpo sintetico da 522 byte, **1 layer e 56 righe**. Non è stato effettuato un controllo visivo manuale della finestra né acquisito uno screenshot.
- Nessun dump proprietario o file SysEx reale è incluso nel repository; i test costruiscono i dati sintetici temporaneamente.

Il [manifest](manifest.json) elenca gli artefatti pubblicati e i loro hash. Le etichette nel viewer sono evidenze `EDITOR_PC2` e candidati strutturali: non sono un test audio o una verifica della compatibilità OS 2.02.
