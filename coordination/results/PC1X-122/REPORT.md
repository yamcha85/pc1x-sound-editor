# PC1X-122 — Lettura LISA ancorata e controllo di un bit

**Risultato statico delimitato:** nell'immagine PC1 OS 2.02 la sola lettura assoluta LISA già identificata da PC1X-065 è un'istruzione che legge **16 bit** dalla sottowindow LISA in un registro CPU. La routine verificata controlla poi il **bit 15** e restituisce nella word bassa `0` se è azzerato, `1` se è impostato. Questo collega un accesso effettivo, distinguibile dalla formazione di un indirizzo, a una decisione del firmware. Non assegna un significato al registro o al bit.

Il grafo recuperato contiene un chiamante diretto alla routine. Nel ramo esaminato il chiamante verifica prima un byte relativo ad A5, di cui lo stato a quel punto non è stato ricostruito. Dopo la chiamata controlla il risultato; il ramo che ripete il test incrementa un contatore e lo confronta con **1000**. Una chiamata intermedia rimane opaca: non è dimostrato che sia un ritardo, né che il numero rappresenti un tempo o un limite effettivo in ogni esecuzione. Il collegamento statico non dimostra che il percorso sia eseguito durante Note On, Release o un'operazione sonora.

## Verifiche e controlli

- Verificati hash di firmware, archivio e mappa 065. I cinque riferimenti alla sottowindow sono riprodotti: quattro formazioni di indirizzo e una lettura; le prime non sono accessi a memoria. Il sito selezionato coincide con l'ingresso di una routine di sette istruzioni e ha un chiamante diretto nel grafo recuperato. L'esistenza di chiamanti indiretti o non recuperati non è esclusa.
- Un controllo applica la stessa classificazione dell'istruzione a una finestra adiacente: il riferimento non rientra nella finestra spostata. Sul byte relativo ad A5 del chiamante, una base ignota resta irrisolta; una base sintetica nota rende calcolabile l'indirizzo nel solo controllo.
- Un test puramente sintetico, **a partire dopo la lettura**, immette nel registro CPU un dato con bit 15 rispettivamente 0 e 1: i rami restituiscono `0` e `1`. Non viene inventata una risposta LISA né eseguita la lettura hardware nel modello.

La routine non presenta un operando base da ricostruire: l'indirizzo della lettura è codificato direttamente nell'istruzione. L'origine del dato resta il registro hardware, non un campo Program o voce verificato. La precondizione discriminante successiva è un **contesto runtime ancorato del chiamante**, con guardia A5 e provenienza del dato documentate, capace di mostrare se e quando la routine è raggiunta; non assumere il contenuto dell'ASIC.

Il risultato riguarda solo il percorso statico, la mappa compatibile OS 2.02 e il circuito documentato. Non stabilisce il ruolo musicale del bit, un trasferimento di parametri alla voce, la compatibilità OS 1.01 o una modifica sicura. Nessuna prova fisica, MIDI, modifica firmware o promozione allowlist.

[Preregistrazione](preregistration.md) · [PC1X-065](../PC1X-065/REPORT.md) · [Audit hardware](../../../docs/pc1x-hardware-voice-interface-audit.md) · [Manifest](manifest.json)
