# PC1X-097 — Preflight del primo Program digitale originale

**NO-GO per un nuovo Program installabile.** Le prove locali confermano due modifiche isolate con readback e ripristino, ma non identificano in modo indipendente la funzione sonora del campo filtro, il dominio e l'algoritmo PC1X nello stesso contesto. L'allowlist rimane invariata.

Il validatore esistente ha verificato sei frame storici da 1419 byte, checksum e packing osservato, corpo di 1218 byte e geometria 290 + 4 × 232. I nomi e i percorsi degli input sono nel manifest. I due frame baseline e i due restore coincidono byte per byte. OS 1.01, destinazione User 001 e origine dalla tastiera sono riferiti dai resoconti, non deducibili dagli hash.

| Caso | Diff completo nel corpo | Evidenza sonora storica | Ripristino |
|---|---|---|---|
| Keymap candidata layer 1 | Solo 453, campo BE16 452–453 da 174 a 177 | Differenza giudicata poco chiara, senza registrazione | Restore identico alla baseline |
| Filter Coarse candidato layer 1 | Solo 474, F4 → 00 | Differenza riferita al ritorno, senza misura o direzione | Restore identico alla baseline |

Il confronto dei byte verifica l'integrità delle catture locali. La funzione di keymap e la risposta sonora non discendono dal solo readback. La convergenza strutturale PC2 e i task 089/091 non dimostrano l'esecuzione PC1X. Il gate 071 resta NO-GO.

La preregistrazione si limita a una futura ricetta Aurora Lead derivata dalla baseline Solar Lead verificata, con al massimo una modifica candidata a offset 474. Un valore nuovo e la combinazione con 453 rimangono UNKNOWN. La coppia storica F4 → 00 è un esperimento di verifica, non un nuovo Program originale validato.

Per H-PC1X-004 lo stato è **NOT READY, NEEDS_EXPLICIT_USER_SESSION** solo dopo risoluzione del preflight. Il singolo ostacolo prioritario è identificare con evidenza indipendente la funzione DSP attiva del primo layer nel contesto PC1X OS 1.01. Restano da confermare in sessione modello, OS, slot non critico e backup attuale. Nessuna prova fisica è stata avviata.
