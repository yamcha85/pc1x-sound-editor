# PC1X-123 — Contesto del chiamante LISA non ancora identificato

**Esito: UNKNOWN sul contesto runtime.** Nel grafo CPU32 già recuperato, una radice candidata ha un collegamento statico al chiamante della lettura LISA di PC1X-122; il chiamante, a sua volta, contiene la chiamata diretta alla routine che legge il chip. Questa catena statica non dimostra che venga percorsa durante inizializzazione, diagnostica, gestione eventi o sintesi.

Prima di analizzare il corpo sono state trovate due radici candidate con chiamata diretta; è stata fissata quella con indirizzo d'ingresso minore. Il percorso più breve nel grafo fino alla chiamata contiene **18 istruzioni**, entro il limite del task, e passa da una chiamata intermedia di cui il risultato e gli effetti sullo stato non sono stati ricostruiti. La prosecuzione dipende anche da condizioni su registri il cui valore all'ingresso non è ancorato. È un percorso possibile nel grafo, non un replay riuscito.

## Guardia e mappa hardware

Il chiamante verifica un byte relativo ad A5 prima del ramo che può chiamare la routine LISA. PC1X-065 ricostruisce un valore A5 all'avvio e una finestra SRAM per la configurazione OS 2.02 compatibile con l'immagine. **Se** A5 conservasse quel valore al punto di interesse, l'indirizzo della guardia cadrebbe nella SRAM; non è stato dimostrato che lo conservi o quale writer abbia impostato il byte. L'immagine firmware non fornisce il contenuto runtime della SRAM: valore e provenienza restano UNKNOWN.

Con A5 ignoto il resolver non produce un indirizzo. Un controllo su una radice errata fissata nel grafo locale non mostra il collegamento diretto scelto; questo non esclude altri percorsi esterni al grafo. Il controllo di riscrittura con valore identico **non è applicabile**, perché non è stato osservato alcun writer della guardia. Non è stata simulata alcuna risposta ASIC né eseguita una prova hardware.

Gli hash degli input 065/122 e il collegamento diretto preregistrato sono stati verificati. Due esecuzioni producono lo stesso risultato locale. Il risultato non estende le conclusioni del controllo bit 15: significato del registro LISA, Note On, Release, unità sonore e scrivibilità rimangono sconosciuti.

La precondizione discriminante è una **radice runtime verificata che raggiunga la chiamata con A5 e writer della guardia conservati**, senza assumere l'esito della chiamata opaca. Fino ad allora questa pista resta sospesa: non scegliere l'altra radice dopo aver visto il risultato e non forzare il valore SRAM.

[Preregistrazione](preregistration.md) · [PC1X-122](../PC1X-122/REPORT.md) · [Mappa hardware PC1X-065](../PC1X-065/REPORT.md) · [Manifest](manifest.json)
