# PC1X-141 — Identificare produttore e primo ripristino del descrittore LFO

Owner PC1X Next. Priorità P1. Dipendenze PC1X-132, PC1X-136, C-PC1X-070. Perimetro LFO e struttura voce; l'evaluatore FUN1 è assegnato a PC1X-139.

## Ipotesi e metodo

1. Nel percorso documentato il descrittore collegato è prodotto e poi selezionato con identità della stessa voce. Partire dal load del puntatore collegato osservato in PC1X-132. Ricostruire all'indietro alias e primo writer, quindi verificare in avanti il ripristino A3. Separare i rami che saltano il layer o pubblicano l'oggetto compilato.
2. Se manca una radice nativa, considerare solo i due percorsi PIT/GPT di PC1X-136. Ancorare abilitazione, vettore dal VBR reale e handler, poi dimostrare dipendenza dal descrittore. Un interrupt attivo non è prova di scheduling della voce. Fissare un massimo di 160 istruzioni statiche e due radici complessive. Nessuna scansione di nuove periferiche.
3. GO Gate A richiede stesso writer e stessa voce, fetch lungo a voce+302, A3 a voce+306 all'ingresso del bersaglio e provenienza dei byte 318–321 al prossimo fetch. Controlli negativi: stesso valore da altra voce, puntatore di callback compilato, A3 ±2, ampiezza errata, timer disabilitato o handler estraneo. Una catena con puntatore preregistrato iniettato artificialmente fallisce.
4. Solo con Gate A positivo, provare due condizioni Note On archiviate e un caso riservato con massimo 3 replay da 80 istruzioni. Fermarsi al primo fetch incerto o alla scrittura discriminante. Senza due attivazioni causali ancorate mantenere cadenza e periodicità ignote. STOP al primo writer/alias irrilevabile entro il budget con indicazione del dato mancante.
5. Consegna: preregistrazione, grafo radicato con scarti, report e manifest. Indirizzi, trace e input local_only. Gate locale applicabile. Nessun MIDI, hardware, firmware modificato, export, Android o promozione.
