# PC1X-086 — Seconda tabella DSP condivisa

La tabella Pitch Depth di Orkid ha una corrispondenza completa e unica di 247 interi signed BE16 in PC1 OS 2.02 e PC2 OS 4.00. I due match sono alla stessa posizione relativa nelle immagini e non si sovrappongono alla tabella FRQ di 082. Le rappresentazioni BE32 e i controlli con due voci scambiate hanno zero match in entrambi i firmware. I sei controlli sintetici confermano iniezione, troncamento e allineamento per entrambe le larghezze.

| Campo PC2, Solar Lead, layer 1, Natural OFF | PCH | Codice +1 | FRQ | Identità |
|---|---:|---:|---:|---:|
| Source 1 Depth | 4/4 | 0/4 | 1/4 | 4/4 |
| Source 2 Min Depth | 4/4 | 0/4 | 1/4 | 4/4 |
| Source 2 Max Depth | 4/4 | 0/4 | 0/4 | 0/4 |
| Valori distinti | 8/8 | 0/8 | 1/8 | 4/8 |

Sono stati ricalcolati nove confronti isolati fra i corpi salvati e le loro baseline fissate. I 12 punti includono una baseline per campo e quattro codici replicati tra Source 1 e Min. Le etichette provengono dai manifest PC2 originali. I punti Max separano PCH dall'identità. Sette codici distinti separano PCH da FRQ. I campioni non includono codici signed negativi.

Il match PC1 è fuori dai confini factory e dagli intervalli di codice di 063. Il match PC2 è fuori dal Primary e dai due siti di calibrazione di 076. La classificazione oltre quei confini resta sconosciuta. La presenza di una seconda tabella indica un secondo formato numerico condiviso. Il suo impiego nelle routine DSP di ciascun firmware e la semantica PC1X OS 1.01 rimangono da verificare.

Lo script locale indicato nel manifest riusa l'estrazione FRQ di 081 e la funzione di ricerca esatta di 082. Calcola le predizioni prima di confrontare i campioni e mantiene gli indirizzi nel dettaglio locale. [Piano fissato](preregistration.md) · [Manifest](manifest.json)
