# PC1X-113 — Continuazione del puntatore corretto

Nei tre testimoni e nelle sei perturbazioni, il replay ha seguito 40 istruzioni dopo la somma del byte signed, senza incontrare una lettura o scrittura diretta attraverso A0 né una sua sostituzione. Sono state osservate altre due somme cumulative ad A0: non costituiscono una sovrascrittura. La traccia controllata non copia A0 in un altro registro durante questa finestra. Un replay strumentato aggiuntivo verifica che entrambe le somme valgono zero in ciascuno dei nove casi: A0 rimane numericamente invariato per tutte le 40 istruzioni dopo la prima somma. Questa osservazione riguarda soltanto questi ingressi, non tutte le esecuzioni possibili. Il budget si esaurisce prima del consumer; non è quindi dimostrata una selezione di campione né la validità dell’indirizzo finale.

Il percorso include un lookup tramite A1, separato dal puntatore A0 osservato; la sua identità musicale e il collegamento al dato finale non sono stabiliti. Le nove esecuzioni riprendono i precedenti ingressi e confrontano valore e coordinata della lettura con PC1X-109. Il testimone con byte invariato conserva l’incremento. Il controllo di offset errato è escluso dalla larghezza della lettura di un byte; il controllo sintetico rileva la sostituzione del writer e l’azzeramento, e verifica che una somma successiva non ripristini la provenienza. Questo controllo verifica la classificazione, non prova il consumer reale. L’assenza di un consumer impedisce di verificare la predizione sullo spostamento dell’accesso o di attribuire regione e oggetto destinatari.

Esito **limitato, nessun GO semantico**. Tracce, indirizzi e script sono local_only. Nessun hardware, modifica firmware, trasmissione MIDI o ampliamento allowlist. La conclusione vale solo per i percorsi e la versione esaminati.

## Continuazione autorizzata dopo il limite iniziale

Una continuazione preregistrata, limitata a 80 istruzioni, raggiunge in 9/9 casi la stessa istruzione `suba.l a0, a1`: al passo 46 per sei casi e al passo 49 per tre. La prova si arresta prima di eseguire l’istruzione, come previsto; il suo significato aritmetico è sottrarre A0 da A1. Il valore A1 prima della sottrazione è uguale fra baseline e varianti dello stesso testimone; A0 è invariato rispetto al valore immediatamente dopo la prima somma. Le predizioni del risultato della sottrazione sono calcolate offline, non osservazioni del risultato eseguito.

Questo è un primo uso diretto del valore derivato: non è ancora una lettura di memoria attraverso il puntatore, né prova dell’identità del dato o della funzione musicale. Le sei varianti modificano anche la base di A0, quindi le differenze previste non isolano da sole l’effetto del solo byte signed. Non si estendono conclusioni a OS o modelli diversi.

## Uso del risultato della sottrazione

In una successiva prova preregistrata la sottrazione è stata effettivamente eseguita nel replay e il risultato ha confermato la predizione aritmetica precedente in 9/9 casi. L’istruzione immediatamente successiva confronta A1 con una costante, sempre in 9/9 casi. La prova si arresta prima del confronto: non sono stati osservati gli esiti del confronto o del ramo che segue.

Questa evidenza documenta un controllo sul valore derivato; non dimostra che si tratti di una selezione di campione, di un limite musicale o di una misura in unità note. Restano valide le cautele sulle differenze fra varianti e sul contesto OS.

## Confronto e primo ramo successivo

Un’ulteriore continuazione preregistrata ha eseguito nel replay il confronto con segno e il ramo condizionale. In tutti i nove casi il risultato della sottrazione è inferiore alla costante signed −15968 e il ramo `bge` non è preso. L’istruzione successiva carica in A1 la stessa costante; il replay si è fermato prima di eseguirla. Questo schema è compatibile con una saturazione inferiore, ma l’effetto completo e il ruolo del valore non sono ancora verificati.

Tutti i casi seguono lo stesso ramo: non c’è qui evidenza di un cambiamento di ramo provocato dalle perturbazioni. La costante è un valore interno, senza unità di misura o interpretazione musicale dimostrate. Non si è raggiunta una lettura di campione né un controllo di scrivibilità.

## Saturazione e lettura indicizzata

Nei nove replay l’assegnazione è stata eseguita: A1 assume effettivamente il valore interno −15968. Tre controlli sintetici per ciascun caso, con ingressi −15969, −15968 e −15967, verificano rispettivamente l’applicazione della soglia, il mantenimento del valore al limite e il mantenimento del valore superiore. Si tratta di un controllo sperimentale locale del percorso di saturazione inferiore, non di una dimostrazione dell’intero dominio.

Il percorso prosegue con una lettura a 16 bit indicizzata con A1 moltiplicato per due. L’indirizzo calcolato e il dato letto sono stati confrontati con l’immagine firmware ancorata tramite hash e mappatura CPU già verificata. Tutti i nove casi leggono la stessa posizione, perché tutti raggiungono la soglia inferiore: le perturbazioni non discriminano quindi il contenuto selezionato in questa prova. Dopo la lettura il replay verifica che la word viene spostata a destra di otto bit, estraendone il byte alto; si arresta prima della successiva copia di quel byte nel registro D0.

La lettura è evidenza strutturale di una tabella indicizzata; non identifica la tabella come campione, frequenza o altro parametro, né dimostra che gli stati ricostruiti rappresentino il comportamento fisico dello strumento. Nessuna semantica musicale o scrivibilità viene promossa.
