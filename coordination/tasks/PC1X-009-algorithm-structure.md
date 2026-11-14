# PC1X-009 — contesti algoritmo DSP1/DSP2 in PC2 Manager

**Priorità 3** · PC2 Manager GUI Wine isolato, MIDI simulato, nessuna prova hardware PC1X.

## Ipotesi, non fatti
Nel cambio Solar Lead Algorithm1→2 il relativo layer 180 passa `01→02`, ma cambia anche DSP1 183 `02→0F` e il byte relativo 227 `05→07`. Il byte 180 **non è dimostrato ID universale di algoritmo**.

## Prova
1. Usa una copia normalizzata stabile di Solar Lead Algorithm1 e salva/riapri una baseline A1.
2. Seleziona Algorithm2 nell'editor e salva/riapri una nuova copia. Registra tutto il layout visibile e diff dell'intero contenitore.
3. Se il menu dispone di **Algorithm3**, selezionalo su una copia della baseline stabilizzata, salva/riapri e misura tutti i byte diversi. Non modificare direttamente il raw180.
4. Dove possibile, torna alla baseline via GUI, riportando manualmente ogni parametro ripristinato automaticamente e verificando se c'è identità byte-per-byte.
5. Confronta i tre contesti per capire quali pannelli DSP esistono e come variano DSP1/DSP2; non attribuire etichette universali ai raw183/199/227. Non fare salti di conclusione sul motore PC1X.

## Deliverable
`coordination/results/PC1X-009/REPORT.md`, manifest, screenshot ammissibili, differenze integrali e limiti. Se Algorithm3 non è presente, documenta precisamente senza inventarlo. Nessun invio a PC1X, firmware immutato.
