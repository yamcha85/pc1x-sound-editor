# Secondo tentativo di PC1X-083

La verifica con il modello CPU32 in sola lettura ha esaminato 1.311 siti di lettura word in PC1 OS 2.02 e 1.422 in PC2 OS 4.00. Ha risolto un indirizzo per immagine. Entrambi sono fuori dalla tabella FRQ. Nessun sito ha prodotto un indirizzo risolto con un offset caricato da una delle regioni factory delimitate o con un indice PC-relative risolto.

Il controllo aggiunge 79 siti PC-relative indicizzati in PC1 e 81 in PC2 rispetto al filtro precedente. Per ogni sito usa fino a 16 istruzioni di storia lineare e registri inizialmente ignoti. Una scrittura, una lettura preliminare di origine non verificata o un'istruzione non modellata azzera lo stato. Il filtro del secondo tentativo conta soltanto indirizzi effettivi risolti. I siti con indice o base ignoti restano indeterminati.

Il controllo sintetico riproduce una lettura word dopo il caricamento di un offset signed e la somma alla base con ADDA.W. Rimuovendo lo slot dalle regioni dati delimitate, la lettura non viene attribuita. Nelle immagini reali resta sconosciuto il percorso dal descrittore DSP alla tabella. I grafi, la mappa candidata PC2 e il perimetro di PC1X-083 restano quelli della consegna iniziale.

Per riprodurre il secondo tentativo, usare il comando di [REPORT.md](REPORT.md) per frq_indirect_probe, aggiungere `--retry` e scegliere un nuovo file di output fuori da Git. Il dettaglio locale e gli esiti del gate sono identificati in [retry-manifest.json](retry-manifest.json).
