# PC1X-130 — Audit del consumatore periodico LFO1

**NO-GO circoscritto alle radici 065/068.** I due percorsi selezionati non hanno fornito insieme un ingresso di servizio indipendente da Note On, l'identità della stessa voce e uno stato d'ingresso verificabile. Il criterio di arresto è scattato prima di nuovi replay. [Grafo, perimetro e scarti](graph.md).

Negli archivi PC1X-128/129, tutte le sei condizioni ordinarie conservano i tre writer di compilazione fino alle due copie Note On. La prima copia scrive il puntatore lungo a +302 della voce, la seconda scrive in ordine fase e valore a +314 e +316. Gli offset sono relativi alla prima voce scratch configurata da PC1X-068. Le due scritture producono otto byte completamente noti con due identità di writer distinte. Su ciascuna condizione, il puntatore copiato è quello restituito dalla routine Shape ed è distinto dal callback che esegue la copia.

L'audit ha verificato 40 riferimenti a input e artefatti, di cui 20 locali. Ha consumato 120 istruzioni statiche uniche e due destinazioni di chiamata già risolte dalle tracce. Il bootstrap stabilisce la base VBR e i due gruppi di puntatori. Il seguito immediato ispezionato inizializza SRAM. La continuazione Note On passa il risultato dell'allocazione ad A4 e conserva un collegamento al blocco della voce. Tale passaggio resta interno a Note On. Nei 145 trasferimenti archiviati dei due testimoni non ricorre come destinazione nessuno dei tre indirizzi restituiti da Shape. Questo confronto riguarda i trasferimenti registrati. Lascia aperti letture come dati e usi successivi.

**Primo prerequisito per riaprire.** Un ingresso di servizio nativo ancorato indipendentemente da Note On, con provenienza verificabile della base voce fino a un accesso a uno degli otto byte. L'audit si arresta a questo confine. Restano aperti il tipo degli oggetti Shape, il calcolo periodico, il comportamento audio e OS 1.01.

Il gate locale e il commit verificato sono nel [manifest](manifest.json). [Preregistrazione](preregistration.md).
