# Ipotesi congelate per il codec LFO

La base della tabella è quella letta dal tag 14 in PC1X-110. Gli indici sono byte unsigned e le entry word big-endian. Nel codice osservato non esiste una guardia di indice prima del lookup; il dominio viene limitato all'intervallo 0–255 indirizzabile dal byte e ai confini dell'immagine, senza affermare che tutte le voci siano valori validi.

Ipotesi esplorativa H1: Hz = 50 × 2^(signed16(word)/1200), arrotondato a due decimali per confrontare il display PC2. Il fattore 1200 è un'ipotesi logaritmica ispirata alla scala in cent, il fattore 50 è calibrato sui quattro punti di derivazione PC2 73, 74, 84 e 85. Controllo di scala H2: stesso esponente con fattore 25. Holdout senza adattamento: codici 47 e 50, valori PC2 visualizzati 2,10 e 2,40 Hz. Controlli ulteriori: indice +1 e word little-endian.

I valori grezzi e le etichette dei due holdout erano stati visualizzati durante l'inventario preliminare, prima di formulare questa ipotesi. Sono pertanto una verifica fuori dal fit, non cieca. Anche le predizioni esplorative di altri codici sono state consultate prima di questa registrazione. Non attribuire una formula PC1 o una precisione generale dalla sola corrispondenza PC2.
