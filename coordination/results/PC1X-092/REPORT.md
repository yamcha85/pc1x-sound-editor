# PC1X-092 — Sezioni Program Sawtooth

Due sezioni oltre ai DSP coincidono fra la ROM PC1 OS 2.02 e il frame GM PC2 Sawtooth Wave. Il confronto usa il directory PC1 e la griglia espansa già ancorati. Solar Lead è l'unico controllo positivo di geometria.

| Sezione | Solar Lead | Sawtooth Wave | Prova mancante |
|---|---|---|---|
| Tag 0x10 / 0x11 | 64/64 byte, 4/4 layer | structural_match, 32/32 byte, 2/2 layer | Variazione fra layer Sawtooth e interpretazione dei campi |
| Tag 0x14 / 0x15, regione LFO | 64/64 byte, 4/4 layer | structural_match, 32/32 byte, 2/2 layer | Variazione fra layer Sawtooth e interpretazione dei campi |
| Tag 0x21 / 0x22, regione inviluppi | contradiction, confini validi in 2/4 layer | unknown, confronto sospeso dopo il controllo | Regola di presenza e corrispondenza dei blocchi opzionali |
| Altre posizioni prima del DSP | Fuori dalla geometria convalidata | unknown, 150 byte espansi per layer fuori copertura | Confini e proiezione tra le due forme |

In Solar Lead il tag 0x22 manca nei layer compatti 3 e 4 mentre è presente nelle rispettive posizioni del PC2 espanso. Ho registrato l'esclusione di questa coppia prima di applicare a Sawtooth le due geometrie convalidate, senza cambiare offset. Le coppie valide su Solar Lead contano rispettivamente 20 e 36 byte di payload variabili fra layer, al netto dei byte tag. Su Sawtooth ogni coppia ha quattro byte tag e 28 byte di payload costanti. L'inversione dei layer è quindi non discriminante su Sawtooth. Lo spostamento di un byte riduce entrambe le corrispondenze a 4/32 e lo scambio dei due blocchi a 28/32 e 16/32.

Il risultato misura uguaglianza e confini delle sezioni nel caso osservato. Restano aperte la semantica, la proiezione delle lacune e la scrivibilità. Il manifest registra gli hash, i conteggi e la riproduzione del confronto locale.
