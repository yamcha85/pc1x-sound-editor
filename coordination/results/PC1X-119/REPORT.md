# PC1X-119 — Cambio DSP congiunto nel compilatore ricostruito

**Esito delimitato: nessuna interazione osservabile nel percorso eseguito.** Nel primo layer Solar Lead PC1 OS 2.02, il cambio congiunto dei tre valori osservati nel passaggio PC2 Algorithm 1→2 lascia invariati i 350 byte scritti nel flusso compilato. Anche i tre cambi singoli lasciano invariato il flusso; il controllo positivo sul byte adiacente cambia due byte. Le posizioni scritte, i valori finali, le maschere di bit noti e la firma dell'ultimo writer per cella sono state confrontate.

| Replay su un testimone Solar Lead | Byte ROM cambiati nella copia volatile | Differenze nei 350 byte compilati |
|---|---:|---:|
| Baseline ripetuta | 0 | 0 |
| Solo selettore | 1 | 0 |
| Solo campo DSP1 candidato | 1 | 0 |
| Solo campo nel terzo blocco DSP | 1 | 0 |
| Tre campi congiunti | 3 | 0 |
| Controllo adiacente | 1 | 2 |

In tutti i sette replay il compilatore legge il selettore, ma non legge gli altri due byte variati: i tre gestori dei blocchi DSP percorrono soltanto i tag nel ramo osservato. Il risultato negativo è quindi coerente con un limite del percorso modellato, **non prova che i parametri siano irrilevanti per il suono**. Non è stato dimostrato un effetto congiunto assente dai singoli, né l'identità audio o la validità di un Program con quei tre byte modificati.

## Ancoraggio e controlli

Il task 117 non aveva confrontato questa combinazione. Gli hash e il diff integrale delle due copie locali PC2-009 sono stati verificati: le tre differenze sono +180 `01→02`, +183 `02→0f`, +227 `05→07`. Il primo layer Solar Lead nel firmware PC1 contiene i tre valori iniziali, con Program e gruppi DSP ancorati. Scanner nativo e geometria espansa collocano i campi rispettivamente nel tag 0x40 +30, nel tag 0x50 +1 e nel tag 0x52 +13; quest'ultimo non riceve una semantica universale. Le sostituzioni sono state effettuate solo su copie in memoria, controllando che cambiassero esattamente i byte previsti.

Le sette esecuzioni preregistrate hanno completato il prefisso e la coda di compilazione ricostruiti. Il verificatore locale controlla diff, letture coperte, byte noti, insieme di celle, firme dei writer finali e controllo positivo. L'ultimo writer è confrontato per posizione, istruzione, larghezza e maschera; non viene dichiarata identità di eventi fra replay separati. L'osservazione riguarda una sola combinazione e un solo layer su OS 2.02, non un dominio completo. OS 1.01, routing, unità audio e scrivibilità restano UNKNOWN; nessuna promozione allowlist.

La prossima precondizione discriminante è un percorso nativo ancorato che **legga almeno uno dei due payload DSP** nello stesso contesto: solo allora confrontare provenienza e destinazione dei valori, senza presumere che il compilatore ricostruito esaurisca i percorsi del dispositivo.

[Preregistrazione](preregistration.md) · [PC1X-117](../PC1X-117/REPORT.md) · [PC1X-009](../PC1X-009/REPORT.md) · [Manifest](manifest.json)
