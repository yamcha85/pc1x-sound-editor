# Ricerca di strutture 232-byte nel firmware PC1X — 13 novembre 2026

## Perché questo esperimento

I 128 Program GM PC2 ufficiali hanno lunghezza binaria \`290 + (N * 232)\` (N = 1..4) e il decoder recupera 293 regioni candidate da 232 byte. Questo offre una **dimensione strutturale candidata** da confrontare con il firmware PC1X, il cui README ufficiale dichiara la presenza di OS e Preset Objects.

**Non è ancora stato dimostrato** che l'oggetto Program PC1X abbia la stessa disposizione; la codifica PC1X v2.02 in segmenti Flash non è stata validata integralmente.

## Primo scanner: falsi positivi

Uno scan MSB-first su 31 frame distinti, campionando ogni 32 byte, ha analizzato **63.054 posizioni** e segnalato **4.425 posizioni** con somiglianza superiore al 30% ogni 232 byte e superiore ai controlli sui soli stride 231/233.

Analizzando i 5 picchi più forti, **tutti i record esaminati contenevano soltanto due diversi byte**, alternati; una periodicità pari a 232 byte era quindi banale e non legata a Program. Lo script [profile_pc1x_232_peaks.py](../tools/profile_pc1x_232_peaks.py) ha falsificato l'interpretazione più semplice.

## Scansione corretta: varietà e stride di controllo

[scan_pc1x_layer_periodicity.py](../tools/scan_pc1x_layer_periodicity.py) scarta i frammenti troppo semplici e confronta la somiglianza a 232 byte con **sette stride di controllo:** 224, 230, 231, 233, 234, 240, 256.

- Controllo PC2: 165 coppie adiacenti di regioni da 232 byte, con somiglianza mediana **89,90%** e differenza mediana rispetto al migliore stride concorrente **+39,90 punti percentuali**. Questo conferma che il controllo discrimina in modo utile **sui dati PC2**, pur senza identificare la semantica dei campi.
- PC1X: 63.054 posizioni considerate; **6.831** scartate dal filtro sull'informazione; **56.223** analizzate per periodicità.
- **82 posizioni** superano i controlli su sette stride concorrenti. Non equivalgono a 82 oggetti: più posizioni vicine descrivono la stessa possibile area.
- Tra i segnali più forti:
  - Frame SysEx dati numero **6**, offset del blocco candidato **57.600**: somiglianza 232-byte **78,37%**, miglior controllo **5,29%**, delta **+73,08 punti**, **43 byte distinti**.
  - Frame numero **27**, offset **61.376**: somiglianza **85,58%**, miglior controllo **19,23%**, delta **+66,35 punti**, **59 byte distinti**.
  - Frame numero **14**, offset **4.096**: somiglianza **63,94%**, miglior controllo **21,15%**, delta **+42,79 punti**, **73 byte distinti**.

Questi punti sono **priorità per ulteriore analisi**, non layer certificati. Possono rappresentare array, lookup-table o blocchi di dati non musicali. Gli offset fanno riferimento alla rappresentazione candidata MSB-first (da verificare); non sono indirizzi CPU o Flash provati.

Il rapporto è stato generato dal [workflow GitHub Actions verificato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43401424134), file \`pc1x-layer-periodicity.json\`.

## Conseguenze per il reverse engineering

1. Evitare il conteggio dei semplici hit a distanza 232 senza **controlli di entropia e stride alternativo**: il primo scan era sovrastimato.
2. Studiare come cluster indipendenti le aree nei frame **6**, **27** e **14**, non assumendo che un hit sia un Program.
3. Confermare prima l'interpretazione dei bit finali di trasporto del PC1X e del suo framing; una decodifica errata può generare strutture spurie.
4. Cercare marcatori comuni, riferimenti a ROM/keymap e possibili delimitatori confrontabili con le strutture PC2.
5. Considerare attendibile un offset di parametro (cutoff, resonance, envelope, ecc.) **solo dopo** correlazioni con oggetti soundware e comportamento documentato.

## Stato complessivo

Il Program SysEx PC2 è ora completamente ricostruibile per gli oggetti originali (138/138, checksum incluso). Il PC1X resta una ricerca su un formato differente. Non abbiamo ancora ricostruito una struttura Program PC1X né un filtro o oscillatore controllabile a livello binario.

**Nessun test o scrittura sullo strumento è stato eseguito.**
