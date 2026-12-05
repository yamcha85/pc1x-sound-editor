# PC1X-134 — Controlli FX documentati e stato dell'evidenza

| Controllo PC1 | Contesto documentato | Limite dell'evidenza | Pagine PC1 |
|---|---|---|---|
| FX Routing | Program e Setup, con scelta per zona nel Setup. Valori None, FX-A, FX-B, Both. | Stato di pannello e comportamento, offset ignoto. | 3-13, 5-22 |
| FXA Select e FXB Select | Selezione per blocco, con ID e nome, associata a Program o Setup. | Il catalogo degli ID è documentato. Attribuzione a record e famiglia FX non verificata. | 3-13, 5-22, B-8–B-12 |
| Parametri dell'effetto corrente | Quattro controlli variabili secondo il preset in FX-A o FX-B. | Nomi e disponibilità dipendono dal preset. Larghezze binarie ignote. | 5-22, B-8–B-12 |
| FX Wet/Dry | Mix A e B del contesto, più Global A>B per invio dall'uscita A al blocco B. | Ruoli di controllo documentati. Codifica e posizione ignote. | 3-14, 5-23, 5-28 |
| FX Bypass | Bypass globale separato per i due blocchi. | Effetto globale indipendente dalla zona da cui viene modificato. | 5-23 |
| FX Chg Mode e FX Channel | Regole globali di selezione. Auto o Panel, con Current o canale designato quando applicabile. | Politica di cambio e contesto MIDI Receive documentati. Campo binario Program-common ignoto. | 5-28 |

## Confini del confronto

| Fonte | Ancoraggio | Esito |
|---|---|---|
| Kurzweil PC1 Musician’s Guide, ©2005, 910401 Rev. B, file Ver4 | Pagine stampate nella tabella. Appendice C, C-3 e C-12, per Classic E Piano, Piano & Strings e Solar Lead. | Le tre schede elencano assegnazioni FX-A/FX-B Wet/Dry. Nessun contrasto FX-A Select per i tre testimoni. |
| Kurzweil PC2 Musician’s Guide, ©2000, 910345 Rev. A | Effects Editor, 4-22–4-23 e 5-25–5-26. Lista preset B-12. | I controlli PC2 e le eccezioni KB3 sono documentati per PC2. Codifica e disponibilità PC1X restano aperte. |
| PC1X-064 / PC1X-106 | Tipo Program, confini e ID di famiglia nel directory del firmware OS 2.02. | Nessun ancoraggio indipendente per famiglia nativa FX o riferimento Program→FX. |
| PC1X-087 / PC1X-094 | Identità dei tre Program e geometria dei layer nel riferimento espanso. | Zero coppie A/B etichettate per FX-A Select, zero byte o risorse FX assegnati. |

La prima ipotesi resta un campo Program-common delimitato. La seconda resta un riferimento directory tipizzato. Nessuna delle due è stata confrontata con byte o promossa a campo candidato. Gli hash delle fonti sono nel [manifest](manifest.json).
