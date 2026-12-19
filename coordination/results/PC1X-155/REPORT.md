# PC1X-155 — Preflight del consumer filtro

Base 1eaa267. Due ipotesi distinte per il byte candidato Filter Coarse: selettore di tabella oppure quantità numerica con segno e trasformazione. Una lettura seguita da indice di lookup dipendente dai tre valori favorirebbe la prima; estensione con segno e calcolo osservabile favorirebbero la seconda, purché stesso writer, layer e algoritmo. La semplice copia non discrimina. Un controllo deve distinguere il byte adiacente e il layer non modificato, con medesima baseline e restore. Queste predizioni non assumono scala PC2 né attribuiscono unità.

Il preflight ricontrolla le due catene di PC1X-152: medesimo hash baseline, solo byte 474 diverso (F4→F5 e F4→00), ripristini identici sul frame e sul corpo. È un confronto raw, con condizioni acustiche e layer attivo non attestati indipendentemente.

PC1X-154 è stato consegnato con STOP per catena di avvio e contesto runtime non ancorati. La registrazione statica Ampenv 154 non è una radice del consumer filtro. **STOP prima di nuove radici o replay**, secondo la scheda. Nessuna evidenza di consumo o conversione è stata acquisita. Per proseguire serve una radice nativa 1.01 indipendentemente collegata al Program/layer e un consumer che legga il byte di payload. Nessuna promozione o prova hardware.
