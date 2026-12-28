# C-PC1X-188 — Effetto del contatore voce nel percorso FUN

Self-review, nessuna revisione indipendente. A 522904 il firmware aggiunge 0x1ff alla word PROGRAM+0x11c; un'altra routine a 171060 sottrae 0x1ff dalla stessa posizione relativa alla struttura raggiunta da VOICE+0x0c. La coppia è compatibile con un aggiornamento legato alla vita della voce, ma non dimostra l'identità di tutti i contesti né l'inizializzazione o il valore corrente del contatore.

Con contatore iniziale ipotetico zero e flag ipotetici 0, 1, 2, i tre replay osservano la scrittura firmware 0x1ff e si fermano immediatamente alla lettura non inizializzata di VOICE+0x2c a 522910. Nessun lettore della word FUN è stato trovato. L'analisi statica individua una scrittura candidata a 203654: per l'indice voce 0 il codice precedente calcola GLOBALS+0x49a. La sua esecuzione e identità sullo stesso oggetto devono ancora essere verificate.

Gli input scelti e le inizializzazioni isolate rimangono ipotesi e non dimostrano lo stato del dispositivo, il suono o la modifica di un Program. Nessun MIDI outbound, scrittura o prova fisica.

## Replica

Usare lo script del [report C-PC1X-186](../C-PC1X-186/REPORT.md), con la correzione dell'interprete C-PC1X-187 e gli stessi input locali. All'interno del ciclo dei tre flag, subito dopo l'assegnazione scratch del flag, aggiungere:

```python
  run.store(n.PROGRAM+0x11c,2,0) # explicitly hypothetical counter
```

La scrittura del contatore si osserva fra gli accessi a 522904; ogni continuazione ha limite 2000 istruzioni. Il target dell'arresto è GLOBALS+32812, equivalente a VOICE+0x2c. Firmware e dump rimangono locali.

## Verifica

Gate metadata-only PASS 3/3 su `d530d3e440729a43e61bc98dc0e087aa414900f6`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-ygc9pzha`. Tre scenari simulati, nessuna prova dispositivo.
