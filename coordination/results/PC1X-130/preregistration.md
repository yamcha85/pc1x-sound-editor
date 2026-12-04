# PC1X-130 — Preregistrazione dell'audit sulla voce LFO1

Base effettiva `4101a09fd46b8dda81d9d8a68bbe214b45919db9`. Verificare gli hash dei manifest 065/068/128/129 prima di usare i rispettivi artefatti. Riordinare i byte delle due scritture 129 a partire dalla radice scratch della voce usata in 068. Per ogni condizione archiviata, verificare valori, maschere, byte e writer osservati alle copie. I riferimenti assoluti restano negli artefatti locali.

## Due percorsi da qualificare, in ordine

1. **Avvio e consegna del controllo.** Esaminare soltanto la radice applicativa e i riferimenti ai vettori già ancorati da 065. Cercare una destinazione di servizio con origine del vettore verificabile e un collegamento alla base voce, distinguendo la posizione dei vettori dall'identità dell'handler e dall'abilitazione della sorgente.
2. **Radice voce e oggetto Shape.** Usare il percorso Note On di 068 e i suoi trasferimenti archiviati, senza proseguire il replay dopo le copie. Verificare separatamente il legame del cursore con la voce del modello e se un trasferimento ancorato raggiunge esattamente il valore restituito da Shape, distinto dal callback di inizializzazione. Un indirizzo restituito, un offset coincidente o una destinazione plausibile sono insufficienti senza confini e consumatore ancorati.

Budget totale di 120 istruzioni di dataflow e due routine chiamate risolte per l'audit statico. Per un replay servono un percorso di servizio indipendente e un ingresso verificabile che conservi almeno uno dei writer della voce, oppure riferimento nativo diretto a un oggetto Shape identificato e delimitato. In assenza di tali prerequisiti, fermarsi e registrare NO-GO circoscritto all'audit, senza ampliare la ricerca.

## Condizioni previste solo dopo il superamento del gate

Solar Lead 20/0, 21/0, 20/1 e Min Rate variato usano esattamente i writer 129. Il cambio di Shape distingue puntatore e word. A Shape costante, il cambio di Phase distingue le due word. Min Rate lascia stabili solo i tre valori iniziali copiati. Prima di ogni nuovo replay fissare sito, origine, larghezza e destinazione, quindi fermarsi alla prima lettura discriminante, sovrascrittura o perdita di provenienza, entro 80 istruzioni aggiuntive per condizione e un chiamante. Il controllo sintetico distingue un writer sostitutivo dallo stesso valore e verifica il rifiuto dell'origine errata. Piano & Strings 0/0 e 20/1 resta riservato per la previsione nuova, con un tetto complessivo di sette condizioni. Periodicità richiede un meccanismo di scheduling e un passo verificati indipendentemente.
