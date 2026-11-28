# PC1X-100 — Preflight della provenienza runtime PC2

**NO-GO al preflight della traccia.** L'eseguibile originale PC2 Manager 1.1 ha l'hash fissato 944faea63bddbe76a355be14c480be88be11a27b3570208cf6064b4123d2db24. Il wrapper ha hash distinto. Il contenitore precedente è configurato senza rete, senza device passati, senza privilegi e con l'input montato in sola lettura; al controllo non era presente /dev/snd.

Nel medesimo tipo di immagine isolata, WineDbg e Wine 32 bit sono disponibili. Su un processo di sistema Wine temporaneo il debugger ha letto registri e memoria e ha installato un watchpoint di scrittura su quattro byte. Questa prova non collega il watchpoint a un buffer PC2 o a un valore visualizzato. Non risultano presenti gdb o strace nell'immagine. Non è stata verificata una via per individuare il buffer del Program caricato e osservare la lettura senza breakpoint software, patch o ipotesi sull'indirizzo.

I valori e i controlli delle famiglie sono fissati nella preregistrazione usando i ledger già esistenti. **Nessun tentativo di ancoraggio al Program è stato eseguito**, perché il punto di origine del buffer rimane sconosciuto e il preflight non dimostra come ottenerlo con gli strumenti e i vincoli dell'incarico. Nessuna routine, chiamante, dispatch o holdout runtime è stato osservato. Il dato successivo necessario è un punto di osservazione del caricamento del Program che permetta di identificare l'indirizzo del buffer senza modificare il codice.

Non si trasferiscono conclusioni alla PC1X. I binari, le catture e i dati dettagliati restano locali.
