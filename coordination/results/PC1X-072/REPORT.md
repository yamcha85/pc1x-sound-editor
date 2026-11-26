# PC1X-072 — Primo uso della word dopo la copia in D0

Il primo uso verificato della word del blocco 0x40 è un **confronto signed con una soglia letta dalla ROM**. Nei tre testimoni OS 2.02 di PC1X-069, incluso quello riservato, il firmware sottrae la soglia signed a 16 bit in A0, scambia A0 e D0, testa il residuo signed a 32 bit e sceglie il ramo con BLT. È confermato il NO-GO per l’editing. La funzione sonora del confronto, l’unità, il dominio e la compatibilità con OS 1.01 restano aperti. [Riepilogo](summary.json)

| Prova | Testimoni | Residuo diverso rispetto al baseline | Stessa soglia ROM | Cambi di ramo |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 3/3 | — | — | — |
| Primo byte, campione reale dello stesso contesto candidato | 3/3 | 3/3 | 3/3 | 0/3 |
| Secondo byte, flip sintetico su record reale | 3/3 | 3/3 | 3/3 | 0/3 |

Il replay controlla sito e target della chiamata e il punto di ingresso fissati da PC1X-069. La lettura iniziale deve conservare gli ultimi writer dei due byte compilati. Da lì, gli eventi di scrittura in A0 devono corrispondere alle tre addizioni in linea e A0 deve arrivare integro alla copia nel chiamato. Dopo la copia, il replay verifica la lettura effettiva da ROM, lo scambio, l’ultimo writer di D0 e i flag prodotti dall’istruzione TST. Una riscrittura numericamente identica perde la provenienza in 3/3 casi. Un valore ignoto ferma BLT in 3/3 perché i flag che legge sono ignoti. La fixture sintetica attraversa sia la soglia signed sia il caso di uguaglianza. [Strumento](../../../tools/pc1x_discovery/pc1x_d0_frontier.py) · [Test](../../../tests/test_pc1x_d0_frontier.py)

I nove residui sono non negativi e raggiungono il fallthrough. L’arresto è il ramo signed, prima di assegnare un ruolo al valore a valle. Il confronto discrimina una soglia interna, ma resta compatibile con più usi, inclusi indice di tabella e normalizzazione. La sola prossima prova proposta è seguire il residuo sul fallthrough verificato fino al primo indirizzo di tabella che dipende da esso, controllando se un singolo cambiamento modifica l’elemento selezionato o solo la coordinata interna. Il risultato rimane circoscritto alla ROM e al replay OS 2.02. Il tracciamento non ha incontrato una barriera ASIC. [PC1X-069](../PC1X-069/REPORT.md)

~~~sh
python -m tools.pc1x_discovery.pc1x_d0_frontier "$ARCHIVE" "$PROVENANCE" "$MEMORY_MAP" "$PRIOR_068" "$PRIOR_069" --local-output "$SCRATCH/new-details.json"
python tools/run_task_checks.py
~~~

Due replay coincidono byte per byte. Il gate locale passa 12/12, inclusi test JVM e build Android. In Python passano 434 test, con due skip perché Windows ha negato i symlink di prova. [Manifest](manifest.json)
