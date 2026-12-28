# C-PC1X-184 — Inizializzazione della struttura canale

Self-review, nessuna revisione indipendente. Nel percorso OS 1.01 che inizia a 202608, il firmware chiama l'allocatore attraverso `GLOBALS-8` a 202862, salva il puntatore in un elemento della tabella `GLOBALS+0x352` a 202900 e avanza di `0x182` byte per ogni struttura canale a 203402. È la stessa tabella usata nel modello per ottenere PROGRAM. Per il callback a GLOBALS-8, le mappature locali di boot portano all'offset immagine 161350.

La routine dell'allocatore visita blocchi e modifica le word di gestione; nel tratto esaminato non è visibile un azzeramento generale dell'area restituita. Questo da solo non prova il contenuto precedente della RAM né l'assenza di altre inizializzazioni. Il percorso chiama successivamente le routine a 207780 e 207420 con il puntatore alla struttura. Nei tratti disassemblati queste inizializzano altri campi; non è stata dimostrata un'assegnazione a PROGRAM+0x2c. Esse richiamano a loro volta altre funzioni, quindi non si può concludere che nessun percorso firmware possa scrivere quel byte.

Il valore iniziale e le condizioni del flag restano ignoti. Non è stato eseguito un replay che lo inventi: il prossimo passo è seguire le funzioni richiamate o i gestori del Program selezionato, ancorando un eventuale writer allo stesso oggetto e contesto. Mappatura del callback e ricostruzione delle tabelle restano ipotesi e vincoli del modello C-PC1X-182, non prova dell'avvio sul dispositivo. Nessun MIDI outbound, scrittura o prova fisica.

## Replica

Usare gli input e lo script di C-PC1X-182; eseguire il prefisso fino alla costruzione di `pointers` e verificare `pointers[-8] - 65536 == 161350`. Disassemblare l'immagine OS 1.01 fissata dallo SHA del report precedente, partendo dagli offset 202608, 207420, 207780 e 161350, con Capstone CPU32/M68K e base 65536. Seguire i confini delle istruzioni dal relativo entry point; gli offset sono relativi all'immagine. Non pubblicare l'immagine o contenuti proprietari. L'identità delle funzioni chiamate direttamente è visibile nei branch del percorso che parte da 202608; l'esame statico non dimostra l'esecuzione di tutti i rami.

## Verifica

Gate metadata-only PASS 3/3 su `1063be4fb42d0e17d17a76226ddcf2bf88913521`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-dlioy7mr`. Replay del flag non eseguito: inizializzazione non ancorata.
