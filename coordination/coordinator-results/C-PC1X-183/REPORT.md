# C-PC1X-183 — Origine del flag runtime del Program

Self-review, nessuna revisione indipendente. Nel replay delimitato di C-PC1X-182, l'istruzione a 522098 scrive il puntatore in VOICE+0x0c; la lettura a 549216 conserva lo stesso writer per tutti e quattro i byte e restituisce l'indirizzo della struttura PROGRAM sintetica. La lettura fallita a 549220 è dunque `PROGRAM+0x2c`, non un oggetto separato. L'istruzione `tst.b` consulta il flag e il ramo successivo può influenzare i flag della voce; non sono stati dimostrati significato musicale o dominio del byte.

Il modello non aveva inizializzato PROGRAM+0x2c. Non è stato identificato un writer firmware che stabilisca il suo valore in questo contesto: non è giustificato assegnare zero e continuare come se fosse un dato reale. Anche il puntatore in VOICE+0x0c è ancorato soltanto alla chiamata simulata con PROGRAM scelto. Occorre trovare il percorso di inizializzazione della struttura del canale e dimostrare quale valore produce nello scenario considerato; le ipotesi e i limiti C-PC1X-182 restano validi. Nessuna prova fisica, MIDI outbound o scrittura dispositivo. Non dimostra comportamento sonoro o editing.

## Replica

Usare lo script del report [C-PC1X-182](../C-PC1X-182/REPORT.md), con gli stessi input locali e le stesse dipendenze; inserire immediatamente prima di `vreads=[q for q in voice.accesses` le seguenti istruzioni, mantenendo la stessa indentazione del corpo del ciclo:

```python
preads = [q for q in voice.accesses if q.kind == 'read' and q.site == 65536 + 549216]
assert len(preads) == 1
assert preads[0].address == n.VOICE + 0x0c
assert preads[0].value == n.PROGRAM
assert len(preads[0].last_writers) == 4
assert all(w is not None and w.site == 65536 + 522098 for w in preads[0].last_writers)
assert n.PROGRAM + 0x2c not in voice.memory
```

Il replay eseguito ha riportato `program_pointer_read [(12, 0, [522098, 522098, 522098, 522098])]`, `program_flag_initialized False`, e stop a 549220 con target `GLOBALS+0x302c`, equivalente a `PROGRAM+0x2c`. La scansione dei potenziali writer diretti richiede analisi dei confini delle istruzioni e del contesto: i candidati disassemblati senza allineamento non costituiscono evidenza.

## Verifica

Gate metadata-only PASS 3/3 su `f597dc1dbe14c2963475e48b648dc696b79805f2`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-5uijmcnm`. Replay locale eseguito; dispositivo non provato.
