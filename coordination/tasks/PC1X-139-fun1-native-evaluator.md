# PC1X-139 — Dimostrare il primo calcolo FUN1 nativo e la destinazione del risultato

Owner PC1X Next. Priorità P0. Dipendenze PC1X-133, PC1X-138, C-PC1X-073. Partire da report, manifest e script locali PC1X-133, e dal controllo A/B del coordinatore. L'analisi di timer e descrittore LFO è assegnata a PC1X-141.

## Ipotesi

Il puntatore lungo a +4 del blocco FUN1 è una continuazione consumata per la stessa voce. Le word a +8/+10 indicizzano i due operandi. I codici 01 e 02, etichettati addizione e sottrazione nei campioni PC2, potrebbero selezionare sul firmware PC1 OS 2.02 routine con risultati diversi. Definire segno, scala fissa, saturazione e modifiche di stato come domande; i nomi PC2 sono solo predizioni.

## Metodo e soglie

1. Fissare hash di immagine, directory e layer. Recuperare un percorso nativo dal compilatore al primo fetch delle tre celle con identità della voce, del writer e del cursore. Delimitare le due risorse tipo 0x73 e i target in Flash. Se il puntatore viene soltanto copiato, fermarsi al primo passaggio mancante. Al massimo due catene e 150 istruzioni statiche. Un ingresso simulato direttamente nella routine può classificare il codice come ipotesi e non soddisfa il gate.
2. Solo con ingresso radicato, fissare prima del replay scala e valori effettivi A/B leggibili come stato della stessa voce. Usare due coppie A/B non commutative e distinte, con almeno un operando negativo se rappresentabile. Variare il solo selettore 01→02 e almeno una sorgente mantenendo l'altra fissa. Confrontare entrambi i writer di Input. Riservare Piano & Strings, già usato per la geometria, per una combinazione nuova. Massimo 12 condizioni totali e 100 istruzioni oltre l'ingresso per condizione.
3. Controlli negativi: A/B scambiati sulla sottrazione, indice o tipo directory errati, puntatore numericamente identico da una voce diversa e uscita priva di quel writer. Un codice con sola saturazione o output coincidente è indeterminato. GO limitato richiede provenienza e operazione discriminante in due casi e nel riservato, più un primo writer con larghezza e valore. L'identità di un destinatario DSP richiede un lettore radicato ulteriore; in sua assenza registrare il confine.
4. STOP su input non inizializzato, sconfinamento, trasferimento opaco o endpoint ASIC non risolto. Nessuna assunzione su esecuzione periodica. Consegnare preregistrazione, relazione sorgenti→risultato, negativi, evidenza aggregata e manifest. Indirizzi, trace e input local_only. Gate locale applicabile. Nessun dispositivo, MIDI, firmware modificato, export, serializer, Android o promozione.
