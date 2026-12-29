# C-PC1X-201 — Dominio iniziale della quantizzazione FUN 20

Self-review, nessuna revisione indipendente. In OS 1.01, la sequenza di selezione porta un ingresso signed 16-bit A allo slot `16 + floor(A/2048)`, da 0 a 31; l'equivalenza con gli shift e la maschera delle istruzioni è stata controllata per tutti i 65.536 valori di A. Un'esecuzione isolata dell'inizializzatore costruisce i 32 puntatori del firmware.

Per tutti i callback il grafo esaminato è finito e senza salti irrisolti. I soli test dipendenti dal dato sono confronti signed di B o del suo complemento; i rami terminano scrivendo word costanti. Le soglie e i loro complementi dividono il dominio B in 80 intervalli. Un interprete indipendente del sottoinsieme, confrontato col replay CPU32 su estremi e punto interno di ogni intervallo, concorda in 7.680 prove; 256 prove aggiuntive attraversano il selettore completo agli estremi dei 32 intervalli A e verificano l'identità del writer del puntatore. Il ragionamento sulle partizioni copre il dominio B **per il codice statico e il modello analizzati**, non prova l'esecuzione sulla tastiera.

Le istruzioni dei callback confrontate coincidono anche in OS 2.02; replay soltanto OS 1.01. L'inizializzatore è eseguito isolatamente come ipotesi e non dimostra l'avvio del dispositivo. Word bassa, attivazione, comportamento successivo, scala fisica e suono restano ignoti. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire il seguente controllo statico delle istruzioni di selezione e poi lo script di partizione e replay. Firmware e dump restano locali.

```python
import os
from pathlib import Path
from tools.pc1x_discovery import cpu32_trace as cpu
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
img = cpu.Image(d,65536,())
expected = ((533712,'asr.w','#$8, d1'),(533714,'asr.w','#$1, d1'),
            (533716,'andi.w','#$fffc, d1'),(533720,'addi.w','#$fad0, d1'),
            (533724,'movea.l','(a5, d1.w), a0'),(533728,'jsr','(a0)'))
for site,mnemonic,operands in expected:
    i = img.decode(65536+site)
    assert (i.mnemonic,i.op_str)==(mnemonic,operands)
```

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


from collections import defaultdict
from capstone import m68k as m
assert hashlib.sha256(o).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert len(writes)==32
for site,op in ((533712,'asr.w'),(533714,'asr.w'),(533716,'andi.w'),(533720,'addi.w'),(533724,'movea.l'),(533728,'jsr')):
 assert image.decode(65536+site).mnemonic==op
for a in range(-32768,32768):
 word=((a>>8)>>1)&0xfffc
 offset=(word+0xfad0)&0xffff;offset=offset-65536 if offset>=32768 else offset
 assert (offset+0x570)//4==16+a//2048 and (offset+0x570)%4==0
print('all_a_slots',65536,flush=True)
allowed={'cmpi.w','blt.b','blt.w','bge.b','bge.w','move.w','rts','not.w','tst.w','clr.w','bra.w'}
cuts={-32768,0,32768};routines=[]
def signed16(x):
 x &= 0xffff
 return x-65536 if x>=32768 else x
for pointer in [w.value for w in writes]:
 routine=cpu.walk(image,pointer,lower=65536+533900,upper=65536+535240)
 assert not (routine.limited or routine.out_of_window or routine.unresolved or routine.decode_stops)
 preds=defaultdict(set)
 for p,targets in routine.successors.items():
  for target in targets:preds[target].add(p)
 visiting=set();visited=set()
 def visit(p):
  if p in visited:return
  assert p not in visiting,'cycle in callback'
  visiting.add(p)
  for target in routine.successors.get(p,()):visit(target)
  visiting.remove(p);visited.add(p)
 visit(pointer)
 for addr,ins in routine.nodes.items():
  assert ins.mnemonic in allowed,(addr-65536,ins.mnemonic)
  k=addr-65536;assert d[k:k+ins.size]==o[k+446:k+446+ins.size]
  if ins.mnemonic=='cmpi.w':
   assert ins.operands[0].type==m.M68K_OP_IMM and ins.operands[1].type==m.M68K_OP_REG and ins.operands[1].reg==machine.D0
   t=signed16(ins.operands[0].imm)
   for cut in (t,-t):
    if -32768<cut<32768:cuts.add(cut)
  elif ins.mnemonic=='move.w':
   assert ins.operands[0].type==m.M68K_OP_IMM and ins.operands[1].type==m.M68K_OP_REG and ins.operands[1].reg==machine.D0
   assert image.decode(addr+ins.size).mnemonic=='rts'
  elif ins.mnemonic in ('not.w','tst.w','clr.w'):
   assert ins.operands[0].type==m.M68K_OP_REG and ins.operands[0].reg==machine.D0
   if ins.mnemonic=='clr.w':assert image.decode(addr+ins.size).mnemonic=='rts'
  elif ins.mnemonic.startswith(('blt','bge')):
   assert preds[addr] and all(routine.nodes[prev].mnemonic in ('cmpi.w','tst.w') for prev in preds[addr])
  elif ins.mnemonic=='rts':
   assert preds[addr] and all(routine.nodes[prev].mnemonic in ('move.w','clr.w') for prev in preds[addr])
 routines.append(routine)
def independent(routine,b):
 pc=routine.entry;v=b;comparison=None
 for _ in range(120):
  ins=routine.nodes[pc];op=ins.mnemonic;next_pc=pc+ins.size
  if op=='cmpi.w':comparison=(v,signed16(ins.operands[0].imm))
  elif op=='tst.w':comparison=(v,0)
  elif op=='not.w':v=signed16(~v)
  elif op=='move.w':v=signed16(ins.operands[0].imm)
  elif op=='clr.w':v=0
  elif op.startswith(('bge','blt')):
   assert comparison is not None
   yes=(comparison[0]>=comparison[1]) if op.startswith('bge') else (comparison[0]<comparison[1])
   if yes:next_pc=cpu.branch_target(ins)
  elif op=='bra.w':next_pc=cpu.branch_target(ins)
  elif op=='rts':return v
  else:raise AssertionError(op)
  pc=next_pc
 raise AssertionError('callback limit')
boundaries=sorted(cuts);samples=set()
for lo,upper in zip(boundaries,boundaries[1:]):
 hi=upper-1
 samples.update((lo,hi,(lo+hi)//2))
samples=sorted(samples);assert len(samples)*32+256<=10000
print('intervals',len(boundaries)-1,'samples_per_slot',len(samples),flush=True)
for slot,routine in enumerate(routines):
 for b in samples:
  regs={machine.D0:b & 0xffff,machine.SP:n.STACK}
  run=state.fork(registers=regs);run.store(n.STACK,4,n.RETURN);run.accesses.clear()
  assert run.run(routine.entry,lambda _,site:site==n.RETURN,limit=120)==n.RETURN
  got=signed16(run.read_register(machine.D0,2));want=independent(routine,b)
  assert got==want,(slot,b,want,got)
 # Both ends of each A bucket, four B controls, full handler and preserved callback provenance.
 for a in (slot*2048-32768,slot*2048-32768+2047):
  for b in (-32768,-1,0,32767):
   regs={machine.A5:n.GLOBALS,machine.A0:n.PROGRAM,machine.A2:n.VOICE,machine.D0:0,machine.D0+1:a & 0xffff,machine.SP:n.STACK}
   run=state.fork(registers=regs);run.store(n.PROGRAM,2,b & 0xffff);run.accesses.clear()
   assert run.run(65536+entry+28,lambda _,site:site==65536+entry+52,limit=120)==65536+entry+52
   rr=[q for q in run.accesses if q.kind=='read' and q.site==65536+533724];assert len(rr)==1 and all(w is writes[slot] for w in rr[0].last_writers)
   results=[q for q in run.accesses if q.kind=='write' and q.address==n.VOICE];assert len(results)==1
   assert signed16(results[0].value>>16)==independent(routine,b)
 print('verified_slot',slot,'callback_samples',len(samples),'full_controls',8,flush=True)
print('PASS callbacks',32,'callback_replays',32*len(samples),'full_controls',256,flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `bf8db88b667b2ccb8abc012e267591087af427db`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-al_yadtw`. 7.936 replay sintetici PASS; dispositivo non provato.
