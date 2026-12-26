# C-PC1X-103 — Identità dei record FX-B OS 1.01

Self-review. A partire da Brass Chamber, la regola di intestazione di pc1x_rom_loader (nome a +6, ID esteso e lunghezza pari) delimita cinque record consecutivi in ciascuna delle famiglie 151 e 152. Gli ID 17, 18 e 21 corrispondono ai nomi della sessione storica. I due intermedi 19 e 20 sono Plebe Chamber e Live Chamber in entrambe. Lunghezze 1192, 1188, 1192, 1192, 1192. Il controllo con base spostata di due byte fallisce in entrambe le serie. Tutti e dieci i record contengono i quattro controlli nel medesimo ordine e con gli stessi intervalli 26, 42, 42.

Ricerca di offset BE32 allineati a due byte. Due match solo per l'inizio di 152/18, zero per 151/18, gli altri otto record, le etichette del tempo e tutti i controlli +1. I due match sono esterni ai record esaminati. Il controllo locale di decodifica a 2, 4 e 6 byte prima dei match non ha restituito un riferimento verificato. Una possibile istruzione logica con operando immediato non costituisce accesso al record. I due match rimangono dati candidati. Nessun collegamento dimostrato al byte Program+60 o alla conversione. Tempo per 16 ignoto. Nessuna esecuzione o nuova prova hardware.

Gate documentale 3/3 PASS su 6ce8d21e5396cd6b3d974c5f26172f8e8cd31fdf. Suite completa e Android NOT RUN. Log locale pc1x-checks-dna7wcol.

Rettifica. Il testo della scheda iniziale era duplicato dal task precedente. Dopo la correzione eee16d4 ho ripetuto i controlli con estrazione dell'ID dai 10 bit bassi della word. Confermati 10/10 record, 40 controlli di riferimento e i due negativi sulle intestazioni. La prima analisi resta esplorativa.

Gate documentale 3/3 PASS su 1c8f6a7605470f53eb2e42ad098990ecfea68201. Suite completa e Android NOT RUN. Log locale pc1x-checks-z9ss11dp.
