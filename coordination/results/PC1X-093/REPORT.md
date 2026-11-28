# PC1X-093 — Ricerca del dispatcher dei codec PC2

**NO-GO per la pista delle tabelle complete LE16/LE32.** Nell'eseguibile originale PC2 Manager 1.1, SHA-256 944faea63bddbe76a355be14c480be88be11a27b3570208cf6064b4123d2db24, nessuna delle due sequenze complete FRQ e PCH compare nei due formati preregistrati. I controlli con due voci scambiate danno anch'essi zero corrispondenze. Il PE è x86 a 32 bit e contiene cinque sezioni. La ricerca copre l'intero file, inclusi dati non mappati; non emergono ancore da classificare per RVA o VA.

I due blob Orkid corrispondono ai pin 081/086. La sequenza FRQ contiene 255 interi e PCH 247. Le predizioni fissate prima della ricerca distinguono le famiglie ai codici 1 e 4. Questo è un confronto di rappresentazioni, non una prova che l'editor memorizzi le sue conversioni come tabelle intere complete.

| Tabella | LE16 | LE32 | Controlli scambiati |
|---|---:|---:|---:|
| FRQ | 0 | 0 | 0 / 0 |
| PCH | 0 | 0 | 0 / 0 |

Il contenitore Wine precedente risulta configurato con rete none, nessun device dichiarato, privilegi disattivati e montaggio di input in sola lettura. Non è stato avviato in questa analisi. L'eseguibile di laboratorio ha hash distinto dall'originale. Nessun consumer o dispatcher è stato verificato e non è stata effettuata una prova della terza famiglia.

Il dato decisivo successivo è un riferimento osservato in lettura a un campo Depth nell'editor isolato, collegato all'input e al valore visualizzato. Rimangono sconosciuti la rappresentazione interna dell'editor e il comportamento del motore PC1X.
