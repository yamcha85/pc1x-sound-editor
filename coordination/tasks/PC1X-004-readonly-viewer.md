# PC1X-004 — primo visualizzatore PC1X desktop (read-only)

**Priorità 1 · Esecutore PC1X Next · Indipendente dall'hardware**

## Obiettivo
Fornire un'applicazione **apribile su Windows** che mostri Program e layer PC1X senza poter modificare, inviare o installare alcun SysEx. La versione iniziale è **solo lettura**. Favorire Python 3 + Tkinter stdlib; alternativa motivata solo se necessaria.

## Base di codice
Riutilizzare `tools/inspect_pc1x_program_layers.py`, `tools/validate_pc1x_next_os101.py`, `tools/inspect_dsp_context_v013.py` e l'atlante `schemas/pc1x-layer-field-atlas-v0.13.json`. Non implementare una seconda decodifica SysEx se è già disponibile. Non assumere che OS 2.02 abbia lo stesso layout.

## Requisiti
1. GUI con **Apri Program** per file `.syx` locale singolo: mostra checksum/validazione, nome se attendibile, numero layer e dimensioni. Per test, modalità esplicita **apri corpo decoded** con 522/754/986/1218 byte e dati sintetici; questo input non prova un frame SysEx valido.
2. Lista layer 1–4, pannello scrollabile campi. Per ciascuno visualizzare offset assoluto del corpo/relativo al layer, raw hex, descrizione, eventuale **label PC2 campionata** e tier di evidenza. Un dato ignoto resta raw, senza traduzione arbitraria.
3. DSP1 `02,03,04,33`, DSP2 `13/14` **solo se il contesto Algorithm2 è confermato**, e rel227 Clipping come byte multiruolo non interamente decodificato. Non presentare `0x04` come controllo definito. Distinguere chiaramente **PC2 editor** da PC1X verificato.
4. Validare dimensioni, checksum, formato; rifiutare frame multipli, dati tronchi, file inesistenti o non supportati. Non modificare file di input.
5. Esportare **solo JSON o report testo descrittivo** (mai Program binario o SysEx modificato). Informare che OS1.01 è solo un allineamento candidato e OS2.02 sconosciuto.
6. Test automatici con corpi sintetici 1 e 4 layer, codici noti/ignoti, errori di input, e **nessun percorso di invio o scrittura**. Documentare avvio Windows. Se GUI non è eseguibile nell'ambiente, testare controller/model separatamente e dichiarare la limitazione.
7. Non includere dump, firmware, ROM o SysEx proprietari nei commit. Non usare `git add -f` per aggirare `.gitignore`.

## Deliverable e criteri di accettazione
Sorgenti in `viewer/` o `tools/`, test in `tests/`, guida `docs/pc1x-viewer-readonly.md`; file `coordination/results/PC1X-004/REPORT.md` e `manifest.json` con prove realmente eseguite, screenshot se disponibili. Criterio: si apre un dato sintetico e appaiono layer/campi/offset corretti, l'interfaccia non modifica suoni, non invia SysEx/MIDI, e gli unknown restano unknown.
