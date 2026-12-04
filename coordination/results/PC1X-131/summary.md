# PC1X-131 — Confronto aggregato dei record Shape

| Shape raw | Tipo in directory | Byte del record | Ingresso compilatore | Indirizzo restituito | Byte della sezione puntata | Byte esaminati |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Shape, famiglia 0x72 | 28 | +12 | +20 | 8 | 24 |
| 20 | Shape, famiglia 0x72 | 68 | +16 | +28 | 40 | 56 |
| 21 | Shape, famiglia 0x72 | 84 | +16 | +36 | 48 | 64 |

Gli offset sono relativi al record esterno. Il valore restituito identifica un indirizzo interno distinto per ciascuno dei tre ID. Il tratto da quell'indirizzo alla fine del record condivide la terminazione composta da lettura lunga postincrementata e salto indiretto. I tre ingressi effettivi nei tratti interni rimangono UNKNOWN con le fonti archiviate.

## Confronto condizionale con il layout della voce

Se A3 entrasse quattro byte dopo la cella del puntatore, i sottoinsiemi decodificati avrebbero i seguenti accessi. Gli offset sono relativi alla cella stessa nella voce scratch. Il confronto riguarda operandi e larghezze, senza presupporre che il dispatch sia già avvenuto.

| Sezione | Letture relative ad A3 | Scritture relative ad A3 | Seguito |
|---|---|---|---|
| Shape 0 | Scavalca i 12 byte intermedi | Nessuna | Fetch lungo a +16 e salto |
| Shape 20 | +4 lungo, +8 word, +10 word, +12 word | +12 e +14, una word ciascuna | Fetch lungo a +16 e salto |
| Shape 21 | Stesse letture di Shape 20 | Stesse posizioni e larghezze di Shape 20 | Fetch lungo a +16 e salto |

Le sezioni 20 e 21 condividono una lettura word indicizzata e gli stessi operandi relativi ad A3. Shape 21 inserisce due shift aritmetici e un'addizione prima della seconda scrittura. La memoria letta tramite il puntatore intermedio e la lettura indicizzata non sono assegnate a una struttura del motore sonoro. Il valore Shape 0 non riceve un'etichetta PC1X.

Il grafo 063 non contiene i puntatori interni fra gli ingressi recuperati, le destinazioni di dispatch archiviate, gli indiretti risolti o le tabelle di puntatori considerate. Il confronto statico con il dispatcher 129 è strutturale. L'ancoraggio di un trasferimento dalla voce resta il criterio discriminante.
