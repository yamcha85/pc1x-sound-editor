# PC1X-069 — Primo parametro sonoro

**Editing volatile NO-GO. Trasmissione NO-GO.** Su tre Program Primary OS 2.02, di cui uno riservato, il replay Note On non legge Filter Coarse. Per la word del blocco 0x40 il codec e il primo consumo sono riprodotti, ma funzione sonora, unità e dominio restano ignoti. [Riepilogo](summary.json) · [Proof card e handoff](proof-card.json)

| Campo e contesto | Lettura e trasformazione | Esito |
| --- | --- | --- |
| Filter Coarse, OS 2.02, tre record di lunghezza diversa, un selettore candidato, algoritmo ignoto | Descrittore DSP +2, un byte. Perturbare il candidato o il byte adiacente +3 produce zero letture; trace, chiamata e valore usato dal chiamato restano identici in 3/3 per ciascun controllo. | Nessuna lettura attribuita nel percorso eseguito. Il fit PC2 signed con bias, il modello unsigned e un lookup restano indistinguibili in questo tratto. |
| Filter Coarse, OS 1.01 riferito, Solar Lead User001, primo layer, algoritmo ignoto | Corpo +474, layer +184. I frame storici riproducono la differenza isolata e il ripristino identico. | L’ascolto storico è soggettivo e senza misure. Il rollback vale per quei frame. PC1X-058 resta una preview sintetica. |
| Word 0x40, OS 2.02, stessi tre record e contesto | Byte +2 e +3 dal tag. Il compilatore calcola 100 × signed8(primo) + signed8(secondo), conserva 16 bit, poi il callback estende con segno e somma 4800. Il valore passa per altre somme, arriva alla chiamata indiretta e viene copiato da A0 a D0 dopo un lookup delimitato nel chiamato. | Il modello signed coincide in 3/3 per ciascun byte, quello unsigned in 0/3. Per il secondo byte, invariato nel corpus, il flip di segno è un controllo sintetico su ingressi reali. La funzione del valore dopo la copia rimane da attribuire. |

La word 0x40 è l’unica pista alternativa perché PC1X-068 verifica l’ultimo writer di entrambi i byte. Per keymap A l’A/B storico copre un solo byte su due. Il lookup osservato riguarda una risorsa del chiamato; l’uso successivo del valore a valle della copia resta da dimostrare. La funzione sonora e la compatibilità fra versioni rimangono distinte. [PC1X-060](../PC1X-060/REPORT.md) · [PC1X-068](../PC1X-068/REPORT.md) · [Audit C-PC1X-064](../../coordinator-results/C-PC1X-064/REPORT.md)

## Replay e controlli

Frame, directory, dispatch, nota interna al layer, velocity di prova, controller neutri e due voci libere come in PC1X-068. Il solo prefisso si arresta sul primo operando scratch successivo privo di origine. Il flusso compilato completo permette di seguire 19 istruzioni fino alla chiamata e di eseguire il tratto delimitato del chiamato fino alla copia. Modificare separatamente ciascuno dei byte di 0x40 cambia il valore letto nel chiamato in 3/3 casi, con lo stesso sito e target. In 3/3 casi il baseline ripetuto coincide, l’overwrite identico perde la provenienza e la word ignota ferma l’uso di A0. Il test sintetico verifica diff singolo, immutabilità e ripristino esatto della copia. I valori del corpus sono campioni. [Strumento](../../../tools/pc1x_discovery/pc1x_parameter_gate.py) · [Test](../../../tests/test_pc1x_parameter_gate.py)

## Handoff a PC1X-071

Usare il ramo NO-GO del gate esistente. La precondizione discriminante è una relazione verificata, sullo stesso OS e algoritmo, fra il valore e il suo effetto sonoro. Per Filter Coarse serve prima un percorso che legga il byte. Se resta necessaria una prova fisica, confrontare due stati già acquisiti o già presenti con stesso Program, algoritmo, layer e un solo byte differente. Dopo autorizzazione specifica, misurare la risposta del filtro con nota, velocity e controller fissati. Uno spostamento riproducibile della frequenza di taglio distingue cutoff da una variazione di solo livello. Fermarsi se manca l’identità dei due stati, se serve una scrittura separatamente autorizzata o se il controllo del livello diverge. Il contratto rimane senza unità e valori ammessi dimostrati. [Preflight C-PC1X-063](../../coordinator-results/C-PC1X-063/REPORT.md) · [PC1X-071](../../tasks/PC1X-071-first-scoped-offline-edit.md)

~~~sh
python -m tools.pc1x_discovery.pc1x_parameter_gate "$ARCHIVE" "$PROVENANCE" "$MEMORY_MAP" "$PRIOR_068" --historical "$CAPTURES_101" --local-output "$SCRATCH/new-trace.json"
python tools/run_task_checks.py
~~~

I due replay finali producono lo stesso riepilogo e lo stesso dettaglio byte per byte. Il gate locale passa **12/12 controlli**, comprese le build Android debug e test e i test JVM. La suite Python ha 431 test superati e due skip perché Windows ha negato la creazione dei symlink. Sono passati catalogo, controllo promozioni e compilazione. Gli input e i trace dettagliati restano esterni al checkout. [Manifest](manifest.json)
