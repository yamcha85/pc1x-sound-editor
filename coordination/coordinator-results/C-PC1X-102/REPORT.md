# C-PC1X-102 — Controlli FX-B in OS 1.01

Self-review. I tre nomi della sessione 9 novembre compaiono due volte ciascuno nell'immagine PC1X-153 verificata prima e dopo. Tutte le sei finestre contengono una sola sequenza Rvrb Time, HF Damping, Size Scale, Density con distanze fra inizi di 26, 42, 42 byte. Ordine inverso assente. Per Sax Chamber il primo controllo inizia a +88 dal nome. Le due serie sono separate dallo stesso scarto per tutti e tre gli effetti. Nelle finestre di otto byte ai lati dei quattro nomi le copie di ciascun effetto coincidono. I blocchi dal nome effetto alla fine di Density differiscono tra le copie in una sola posizione, due byte dopo la fine del nome effetto. Tra effetti diversi solo il contesto di Rvrb Time varia, all'ottavo byte dopo la fine dell'etichetta. Questo dato non coincide con i codici osservati 5, 14, 20, 27. I 17 byte prima dell'etichetta successiva non bastano per una tabella diretta di 28 voci da un byte.

Nessun gruppo univoco per la ricerca dei riferimenti diretti. La doppia occorrenza suggerisce di verificare le intestazioni e i confini dei record. Tempo per 16 ignoto. Nessuna esecuzione o nuova prova hardware.

Gate documentale 3/3 PASS su f4df43631cf3d4480d920cc9dffebd4d8a22dd7e. Suite completa e Android NOT RUN. Log locale pc1x-checks-ketgldim.
