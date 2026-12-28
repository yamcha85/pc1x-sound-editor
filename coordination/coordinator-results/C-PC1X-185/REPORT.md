# C-PC1X-185 — Scenari espliciti del flag canale

Self-review, nessuna revisione indipendente. In tre continuazioni sintetiche, con PROGRAM+0x2c scelto rispettivamente 0, 1 e 2, il modello passa attraverso il ramo relativo e si arresta in tutti i casi alla lettura di un puntatore non inizializzato in GLOBALS-0x584, a 549592. Nessuna delle tre tracce ha raggiunto un lettore ancorato della word FUN. I tre valori sono ipotesi, non un valore letto dalla tastiera. Essi coprono gli esiti di zero e del bit 1 nel tratto esaminato; non dimostrano l'equivalenza di tutti i valori o percorsi successivi.

Il controllo statico ha individuato a 546332 una LEA PC-relative e a 546336 la scrittura candidata del puntatore in GLOBALS-0x584. Il callback risultante e l'esecuzione di quel tratto devono ancora essere verificati nel medesimo modello. Restano valide le ipotesi delle inizializzazioni isolate, del Program e della continuità del controller riportate in C-PC1X-182; nessuna prova fisica, MIDI outbound o scrittura dispositivo.

## Replica

Usare lo script del [report C-PC1X-182](../C-PC1X-182/REPORT.md), con gli stessi input locali; inserire il seguente frammento appena prima della riga `globalreads=[q for q in voice.accesses ...]`, conservando l'indentazione. Il fork riprende i registri del primo arresto e introduce un byte ipotetico in sola memoria scratch.

```python
 assert outcome=='STOP_uninitialized scratch read'
 for flag in (0,1,2):
  run=voice.fork(resume=True)
  run.store(n.PROGRAM+0x2c,1,flag)
  def find_output():
   return [q for q in run.accesses if q.kind=='read' and q.address<=output.address and output.address+2<=q.address+q.width and all(q.last_writers[output.address-q.address+i] is output for i in (0,1))]
  try:
   stopped=run.run(65536+549220,lambda state,site:site==n.RETURN or bool(find_output()),limit=2000)
   res='anchored_read' if find_output() else 'return'
   print('scenario',flag,res,'site',stopped-65536,'steps_accesses',len(run.accesses),flush=True)
  except machine.ReplayStop as exc:
   print('scenario',flag,'STOP',exc.reason,'site',None if exc.site is None else exc.site-65536,'target_global',None if exc.target is None else exc.target-n.GLOBALS,'steps_accesses',len(run.accesses),flush=True)
  flagreads=[q for q in run.accesses if q.kind=='read' and q.address==n.PROGRAM+0x2c]
  print('flag_read_sites',flag,[(q.site-65536,q.value) for q in flagreads], 'anchored',[(q.site-65536,q.width) for q in find_output()],flush=True)
```

La prima lettura del flag avviene a 549220 in tutti gli scenari; la lettura del bit avviene a 549232 solo nei casi 1 e 2. Il target dell'arresto è GLOBALS−1412. I limiti di 2000 istruzioni sono per ciascuna continuazione.

## Verifica

Gate metadata-only PASS 3/3 su `d02a7817ebf07c64f4ea917a9b5038e6f9c8a50e`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-04xti4qq`. Tre scenari simulati, nessuna prova dispositivo.
