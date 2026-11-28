# PC1X-087 — Due riferimenti Primary espansi recuperati

Classic E Piano e Piano & Strings sono ora disponibili localmente in forma espansa nativa di PC2 Manager 1.1. Tutti i gruppi DSP corrispondono, nello stesso ordine, ai record factory delimitati in PC2 OS 4.00. Anche il banco PC1 OS 2.02 contiene gruppi identici per i due Program.

| Riferimento | Gruppi PC2 4.00 | Gruppi PC1 2.02 | ID principali distinti nella sola forma espansa |
|---|---:|---:|---:|
| Classic E Piano, calibrazione | 3/3 | 3/3 | 2 |
| Piano & Strings, riservato | 4/4 | 4/4 | 4 |
| Solar Lead, controllo positivo 077 | 4/4 | 4/4 | 2 |

I nomi e gli ID di record coincidono con la catena Primary. Le lunghezze delimitano i record fino all'intestazione successiva. La posizione del corpo deriva dalla lunghezza prima del payload e i blocchi a passo 232 sono verificati nella sola rappresentazione espansa. Nel confronto, lo scambio dei primi due gruppi distinti e lo spostamento di un byte sono respinti in tutti e tre i riferimenti. Il controllo Program errato è respinto anche confrontando il solo primo gruppo. Totale 7/7 controprove.

Partendo dalla copia verificata A1, sono stati aperti nell'editor i due Program preregistrati e confermati con OK senza modificare controlli. Dopo il salvataggio della copia di lavoro, la riapertura e il nuovo salvataggio degli stessi Program hanno prodotto un archivio byte-identico. Gli hash degli originali Internal e A1 corrispondono ai riferimenti. Il contenitore Wine verificato usa rete disattivata, nessun device passato, nessun /dev/snd e l'eseguibile di laboratorio con MIDI simulato. Gli archivi e i dettagli del controllo restano locali.

I tre riferimenti soddisfano il prerequisito PC2 di 084. Il campo espanso riservato è stato controllato solo per la varietà degli ID. La proiezione compatta resta da provare separatamente, e la corrispondenza dei gruppi su PC1 2.02 conserva la provenienza espansa PC2. [Piano fissato](preregistration.md) · [Manifest](manifest.json)
