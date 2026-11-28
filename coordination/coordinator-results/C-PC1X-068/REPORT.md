# C-PC1X-068 — Verifica indipendente Pitch Depth

Ho letto direttamente i due blob Orkid fissati in C-PC1X-067 (tree a8490457e7adaa45a7b7dc976ef63d8abde909f7). getFParamPCH chiama getVelTrack98 per velocity, Source1 Depth e Source2 Min/Max. Ho estratto in JavaScript i 247 interi della tabella di getVelTrack98 e calcolato l'indice signed8 + 123 senza fitting, confrontando i valori con i tre campi dell'atlas v0.14 sul commit 29262fcf80ac02b052b4bbd642f25bfbf9c0d672.

| Campo PC2 | Corrispondenze | Codice +1 |
|---|---:|---:|
| Pitch Source1 Depth | 4/4 | 0/4 |
| Pitch Source2 Min Depth | 4/4 | 0/4 |
| Pitch Source2 Max Depth | 4/4 | 0/4 |

12/12 osservazioni, 8 codici distinti. Le prime due serie hanno gli stessi quattro codici, non sono 8 valori indipendenti. I quattro Max Depth distinguono la conversione dall'identità; nessun valore negativo osservato in questo confronto. Risultato indipendente di calcolo su metadati PC2, non nuova osservazione GUI o verifica dei file locali. Non eseguiti firmware, Android, gate Python, hardware. Nessuna semantica o scrittura PC1X promossa. Prossimo esperimento: PC1X-086, ricerca esatta della seconda tabella.
