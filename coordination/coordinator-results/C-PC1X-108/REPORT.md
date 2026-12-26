# C-PC1X-108 — Percorso firmware verso il display

Self-review. Le tre configurazioni SIM candidate in ciascuna immagine restituiscono le stesse sei finestre di PC1X-171. Il confronto non identifica la revisione installata né un percorso di avvio 1.01. La mappa della scheda non fornisce una conversione in secondi.

Con gli hash PC1X-153 e PC1X-063 verificati prima e dopo, ho cercato operandi relativi al PC, inclusi quelli indicizzati con estensione lunga. I controlli LEA sintetici a 16 e 32 bit passano dopo la correzione del test del bit di estensione. Per ciascuna immagine due candidati nella finestra ±16, uno al controllo −1 scartato per decodifica incompatibile, zero a +1. I nove valori adiacenti al match di C-PC1X-106 restano identici nelle due immagini e non dimostrano accesso alla tabella in centesimi.

**Accesso statico verificato alla tabella in decimi.** Una routine di tre istruzioni carica l’argomento word dallo stack, legge la word all’indirizzo PC dell’estensione più displacement a 32 bit più il doppio dell’indice e ritorna. La base coincide esattamente con il candidato in decimi. La routine e la tabella traslano entrambe di 406 byte tra versioni. Tre riferimenti alla routine in ciascuna immagine, zero a ingresso +1. Due sono associati a formati in secondi con una e due cifre decimali. L’indice 16 produce 22. Il collegamento al descrittore FX e la scelta della formattazione richiedono la verifica dedicata. Nessuna esecuzione o prova fisica.

Gate documentale 3/3 PASS su b98d6123718f874608de287c1197a24e8f4cca99. Suite completa e Android NOT RUN. Log locale pc1x-checks-stgtrib4.
