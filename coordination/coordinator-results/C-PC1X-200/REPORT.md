# C-PC1X-200 — Tabella di quantizzazione FUN 20

Self-review, nessuna revisione indipendente. L'inizializzatore firmware isolato a 533822 costruisce 32 puntatori consecutivi a partire da GLOBALS−0x570; ogni scrittura è stata osservata e ogni destinazione è decodificabile come codice. Il gestore FUN 20 usa A per selezionare un puntatore e passa B al callback. La ricostruzione e l'esecuzione dell'inizializzatore sono ipotesi del modello, non prova dell'avvio della tastiera.

Otto coppie sintetiche verificano tre selezioni: con A=0, slot 16 restituisce zero per i tre B provati; con A=2048, slot 17 restituisce −32768 per B negativo e 32767 per B non negativo nei casi provati; con A=−2048, slot 15 inverte i due risultati nei casi provati. In ogni replay il puntatore letto è associato allo stesso writer dell'inizializzatore. Non sono stati verificati gli altri 29 slot né l'intero dominio, quindi la funzione 20 resta non supportata nel lettore generale. La word bassa, l'attivazione, il comportamento successivo, il suono e i valori runtime restano ignoti. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire l'inizializzatore e gli otto replay isolati di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
z,=[z for z in records if z.family==115 and z.ident==20];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');assert entry==533682
state=machine.Replay(image,n.REGIONS,{machine.A5:n.GLOBALS,machine.A0:0,machine.A1:0,machine.D0:0,machine.SP:n.STACK})
assert state.run(65536+533822,lambda run,site:site==65536+533842,limit=400)==65536+533842
writes=[z for z in state.accesses if z.kind=='write' and z.site==65536+533838]
print('table_writes',len(writes),flush=True)
for i in range(len(writes)):
 w=writes[i];assert w.address==n.GLOBALS-0x570+4*i and w.width==4
 print('slot',i,'pointer',w.value-65536,'decoded',image.decode(w.value) is not None,flush=True)

inputs=((0,-32768,0,16),(0,0,0,16),(0,32767,0,16),(2048,-32768,-32768,17),(2048,0,32767,17),(2048,32767,32767,17),(-2048,-32768,32767,15),(-2048,32767,-32768,15))
for a,b,want,slot in inputs:
 regs={machine.A5:n.GLOBALS,machine.A0:n.PROGRAM,machine.A2:n.VOICE,machine.D0:0,machine.D0+1:a & 0xffff,machine.SP:n.STACK}
 replay=state.fork(registers=regs);replay.store(n.PROGRAM,2,b & 0xffff);replay.accesses.clear()
 try:
  assert replay.run(65536+entry+28,lambda run,site:site==65536+entry+52,limit=100)==65536+entry+52
 except machine.ReplayStop as exc:
  print('STOP',a,b,exc.reason,'site',None if exc.site is None else exc.site-65536,'target',exc.target,flush=True);raise
 reads=[q for q in replay.accesses if q.kind=='read' and q.site==65536+533724];assert len(reads)==1
 assert reads[0].address==n.GLOBALS-0x570+4*slot and all(w is writes[slot] for w in reads[0].last_writers)
 results=[q for q in replay.accesses if q.kind=='write' and q.address==n.VOICE];assert len(results)==1
 high=(results[0].value>>16)&0xffff;high=high-65536 if high>=32768 else high
 assert high==want,(a,b,slot,want,high)
 print('pair',a,b,'slot',slot,'high',high,flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `36fcb5ccfed4e7150570a4de4c25f94140eac0c1`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-ztq1e_fu`. Otto coppie sintetiche PASS; dispositivo non provato.
