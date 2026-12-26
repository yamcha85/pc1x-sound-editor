# C-PC1X-107 — Indirizzi CPU e conversione del riverbero

Self-review. Con aligned_block ho ricostruito 27/27 blocchi del pacchetto PC1X-153 e verificato l’uguaglianza integrale con l’immagine locale. Base CPU 65536. Hash PC1X-153 e PC1X-063 verificati prima e dopo. Le tre finestre di 56 byte di C-PC1X-106 e i primi 116 byte dei due Sax Chamber ricorrono una sola volta per immagine. Le finestre sono identiche tra le due versioni, con rilocazione di due tabelle e dei due record. Il confronto con OS 2.02 serve solo da controllo strutturale.

Per le tre tabelle, zero match BE32 allineati entro ±16 byte dagli indirizzi CPU, zero controlli +1 in entrambe le immagini. Per Sax Chamber in 1.01, rispettivamente 2 e 95 match, contro 57 e 122 controlli +1. In 2.02 zero match, controlli 2 e 0. Un solo match esatto in 1.01, per 152/18. La decodifica locale mostra un salto indicizzato PC-relative. Le due word del match si inseriscono in una serie di sei scarti crescenti, con destinazioni compatibili con il salto. Un altro match, a −14, copre due displacement di una copia tra registri di indirizzo. Nessun accesso assoluto dimostrato. Stop per assenza di collegamento dal byte Program+60 alle tabelle.

Per il codice 16, 2,2 s resta la previsione condivisa. C-PC1X-100 ha già escluso una cattura indipendente nel corpus verificato. La prova discriminante è una lettura di pannello associata al codice 16, con FX-B 18 e ritorno identico alla baseline. Nessuna esecuzione firmware o nuova prova fisica. Campo in sola lettura.

Gate documentale 3/3 PASS su 32889fdaff1ab58175ec3292cc48063bbf96028d. Suite completa e Android NOT RUN. Log locale pc1x-checks-7xy_clst.
