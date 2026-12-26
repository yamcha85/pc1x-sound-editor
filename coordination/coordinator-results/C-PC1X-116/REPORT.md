# C-PC1X-116 — Ancoraggio del display relativo al filtro

Self-review. Su PC1X-153, ricerca ASCII senza distinzione di maiuscole. Coarse, FRQ e Cutoff assenti. Due occorrenze Lowpass, una in una stringa più lunga, l’altra raggiunta da un riferimento assoluto che carica l’etichetta nel formatter 87 di FX-A. Nessuna delle due ha il descrittore cercato. Cinque occorrenze Resonance, tutte in descrittori FX-A della famiglia 151, ID 300, 301, 302, 305 e 307. Selettore 1 in tutti i casi. Nessun riferimento assoluto o PC-relative a queste cinque etichette o ai rispettivi descrittori.

Controllo positivo Rvrb Time. 96 occorrenze, tutte riconducibili al formato di descrittore provato, 79 con selettore 61. La scansione PC-relative produce un candidato sull’etichetta e uno sul controllo +1. Il candidato non decodifica come istruzione. Nessuna nuova radice del filtro di layer. Perciò il percorso previsto verso tag 0x50 +2 resta non verificato e le due variazioni PC1X-155 non consentono di stabilire unità e dominio. Nessuna esecuzione firmware o hardware. Il prossimo ancoraggio utile deve partire dal selettore di funzione DSP e dalla lettura del payload del layer, con un riferimento indipendente dal formatter FX.

Gate documentale 3/3 PASS su b5a5354ed69bdfab21f551d1a63127f928bf5344. Suite completa e Android NOT RUN. Log locale pc1x-checks-yxlqhiw8.
