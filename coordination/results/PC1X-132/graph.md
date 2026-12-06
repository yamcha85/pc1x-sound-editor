# PC1X-132 — Dal writer del nodo al descrittore collegato

V è la base della voce scratch in PC1X-068. P è la cella del puntatore Shape, a V + 302. I valori assoluti restano nell'artefatto locale. Gli offset seguenti derivano dalle copie archiviate o dalla decodifica statica dei percorsi indicati.

```text
Dispatch di inizializzazione dal flusso compilato
  └─ writer nativo del nodo
       ├─ P−8    puntatore al codice del nodo
       ├─ P−4    slot lungo inizialmente azzerato
       └─ P      primo campo copiato dal callback Shape
            ├─ P+12  fase, due byte
            └─ P+14  word, due byte

Codice del nodo, analisi statica condizionale
  A3 all'ingresso = P−4 → salta lo slot lungo → salva P nel descrittore corrente
  → carica il descrittore collegato → carica il suo cursore → fetch lungo → salto
                                 ⋯
            da verificare che quel cursore ripristini P nella stessa voce
```

| Percorso | Collegamento verificato | Confine |
|---|---|---|
| Nodo precedente alla copia | Due archi archiviati raggiungono il writer prima del callback Shape. Due postincrementi di quattro byte legano l'intestazione a P−8. Il codice scritto lì passa fra descrittori e ricarica A3. | Origine del descrittore collegato e identità del cursore ripristinato sconosciute. |
| Pubblicazioni nella voce e collegamento del frame | Le due pubblicazioni nell'oggetto voce conservano il puntatore del flusso compilato e il relativo callback. Il frame fornisce il collegamento usato quando l'inizializzazione scrive i nodi. | Entrambi appartengono alla preparazione Note On. Raggiungibilità indipendente del flusso voce ancora aperta. |

La coppia di istruzioni che legge un puntatore lungo via A3 con postincremento e salta indirettamente compare nel dispatcher compilato, nel codice del nodo e nelle sezioni Shape di PC1X-131. Operandi e larghezze coincidono. Le istanze hanno siti distinti e operano su cursori con origini diverse o ancora irrisolte.

| Campo | Da P | Da A3 all'ingresso ipotizzato |
|---|---:|---:|
| Puntatore Shape, quattro byte | +0 | −4 |
| Fase, due byte | +12 | +8 |
| Word, due byte | +14 | +10 |
| Prossimo fetch nelle sezioni Shape | +16 | +12 |

I tre controlli statici, ripetuti sulle sei copie archiviate, convalidano il predicato di identità e geometria. Il Gate A richiede anche il trasferimento radicato e la provenienza del descrittore, che restano da dimostrare.

Gli intervalli a voce+306–313 e voce+318–321 sono fuori dalle copie accertate. Il primo comprende gli otto byte tra puntatore e fase. Il secondo coincide con l'intervallo del fetch successivo atteso. In un percorso nativo occorre stabilire chi inizializza quei byte e verificare la loro provenienza nella stessa voce. [Audit C-PC1X-070](../../coordinator-results/C-PC1X-070/REPORT.md).

## Controlli geometrici aggiunti da C-PC1X-070

| Proiezione o mutazione | Risultato |
| --- | ---: |
| Operandi decodificati, con A3 d'ingresso a V+306 | 6/6 concordanti |
| A3 spostato di −4, −2, +2 e +4 byte | 24/24 respinti |
| Una scrittura fase o valore alla volta da word a long, a cursori fissi | 10/10 respinti sui cinque casi 20/21 |

Nel caso Shape 0 la proiezione ha un solo fetch terminale e zero scritture. Nei casi 20/21 le proiezioni portano alle due scritture word previste. Le proiezioni registrano A3 prima e dopo ciascun accesso diretto. Il writer del prossimo puntatore rimane ignoto in tutti i casi.
