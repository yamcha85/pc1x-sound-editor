# PC1X-126 — Prima trasformazione Shape LFO1 nel compilatore PC1

Le nove chiamate indirette OS 2.02 hanno raggiunto il target osservato in [PC1X-125](../PC1X-125/REPORT.md) e sono tornate al chiamante in 3–7 istruzioni. Il chiamante ricava l'ingresso in D0.w dal byte candidato Phase tramite maschera dei due bit bassi e rotazione a destra di due bit. Tutti i testimoni hanno Phase pari a zero.

| Program | Variazione Shape | D0.w in ingresso | D0.w al ritorno | Indirizzo A0 al ritorno |
|---|---:|---:|---:|---|
| Solar Lead | 20 → 21 | 0 | 0 → 4096 | cambia |
| Classic E Piano | 0 → 20 | 0 | 0 → 0 | cambia |
| Piano & Strings, riservato | 0 → 20 | 0 | 0 → 0 | cambia |

Per il codice 0, l'istruzione di azzeramento scrive D0.w. Per 20, l'addizione raddoppia la word. Il codice 21 percorre lo stesso raddoppio e termina la trasformazione della word con uno spostamento aritmetico a destra di un bit, somma 0x4000 e spostamento aritmetico di due bit. La decodifica mostra un complemento condizionale per overflow nei codici 20 e 21. Nei nove replay l'ingresso zero percorre il ramo senza overflow. Nei tre target l'ultima istruzione prima del ritorno forma un indirizzo distinto in A0. Il modello osserva le scritture dei registri e gli accessi allo stack per chiamata e ritorno. Il valore letto al ritorno conserva per tutti i quattro byte il writer della chiamata.

Variando solo Min Rate, target, ingresso e risultati D0.w e A0 restano stabili in 3/3 casi. Gli accessi prima del trasferimento corrispondono esattamente alle evidenze private PC1X-125 per le nove condizioni. Gli hash degli artefatti locali 110 e 125 e quelli degli input del replay sono stati verificati. Il manifest identifica lo script e lo stato privato con maschere di conoscenza di registri e flag.

La prova si arresta al ritorno. Sono stati osservati un calcolo a 16 bit e la formazione di un indirizzo, mentre l'uso successivo della word e dell'indirizzo rimane aperto. Le prove attestano soltanto il caso Phase zero nel compilatore OS 2.02. La forma d'onda prodotta e il ruolo dell'indirizzo devono ancora essere verificati. Il codice 0 rimane senza etichetta verificata sulla PC1X.

[Preregistrazione](preregistration.md) · [Manifest](manifest.json)
