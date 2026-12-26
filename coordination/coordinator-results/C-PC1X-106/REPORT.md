# C-PC1X-106 — Verifica dei candidati Reverb Time

Self-review. Ripetuta la selezione di C-PC1X-105 su PC1X-153. Normalizzando in millisecondi, le serie in centesimi e millisecondi coincidono per 28/28 voci. Quella in decimi coincide da 5 a 27 inclusi, 23/28. Tutte sono strettamente crescenti, il confronto traslato di una voce fallisce. In tutte, 16 vale 2200 ms. Le serie proseguono ai margini della finestra, quindi il confronto non determina i confini del dominio.

Entro ±16 byte dalle tre basi, un solo match BE32 allineato, per la voce precedente alla base candidata in centesimi. È l’ultimo di almeno nove valori a 32 bit crescenti che rientrano nell’immagine. La decodifica locale con Capstone 5.0.7 M68K 020 a −2, −4 e −6 non restituisce un’istruzione che copra il match. Entro ±16 byte dal match, un solo rinvio a −10, interno a un record 145/3. Controlli +1 tutti negativi. Nessun percorso eseguibile dimostrato.

Nei dieci record, il terzo byte dopo Rvrb Time vale sempre 28. L’ottavo varia tra i cinque preset ma coincide tra le due copie di ogni preset. Il dato 28 è compatibile con la finestra, senza prova che sia una lunghezza o un indice. Nessun selettore strutturale verificato. Il collegamento tra Program+60 e la conversione resta aperto. **2,2 s è una predizione offline**, campo in sola lettura. Nessuna esecuzione firmware o prova hardware.

Gate documentale 3/3 PASS su 84e16df19c39ec3c153e71fb7b5418b4e6d95869. Suite completa e Android NOT RUN. Log locale pc1x-checks-x9shlwi_.
