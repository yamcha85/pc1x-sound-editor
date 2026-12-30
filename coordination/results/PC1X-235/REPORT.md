# PC1X-235 — Simulazione iniziale quantizzazione FUN 20

Il comando `--fun-simulate` supporta anche la FUN 20 usando l'immagine OS 1.01 locale fissata, l'inizializzatore firmware dei callback e un replay limitato in sola memoria scratch. Il simulatore verifica identità del writer del puntatore e word alta nota; rifiuta immagini diverse e input fuori dominio. La word bassa resta ignota. Gli input sono ipotetici e l'esecuzione isolata non prova attivazione, comportamento successivo, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **tutti i 1.029 blocchi FUN censiti per la sola inizializzazione**: 389 sono codice 70 denominato NONE, 640 sono altri codici supportati. Uno dei 640 richiede la word bassa B esplicita per la FUN 55. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Per FUN 20 sono stati confrontati tutti i 32 slot, 80 intervalli B e i loro estremi e punti interni: 7.680 replay del callback, 7.680 replay della nuova implementazione e 256 controlli del percorso completo PASS. Test mirati 40 PASS; tre casi CLI e un rifiuto fuori dominio PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 103 1 --fun-simulate 1 -1 1` restituisce una word alta iniziale ipotetica −32768. I valori reali delle sorgenti rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script verifica i callback e confronta l'implementazione su ogni intervallo; il secondo controlla il corpus factory e il rifiuto della word B mancante.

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
from tools.pc1x_discovery.pc1x_fun20_simulator import Fun20Simulator
simulator=Fun20Simulator(d)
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
  assert simulator.initial_high_word(slot*2048-32768,b)==want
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
print('PASS callbacks',32,'callback_replays',32*len(samples),'simulator_replays',32*len(samples),'full_controls',256,flush=True)

```

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();expected={1:0,2:-2,3:-1,4:0,9:-1,22:0,61:0,64:0,70:0,18:-1,37:-2,41:0,43:32767,6:0,39:-1,42:0,63:0,69:1,31:0,32:32766,55:1,68:0,20:-32768};n=0
for pi,p in enumerate(a.programs,1):
 for li,_ in enumerate(p,1):
  x=a.decode(pi,li);n+=1
  for number in range(1,5):
   code=x[f'fun{number}'].get('function_code')
   if code is None:continue
   if code in expected:

    if code==55:
     try:a.simulate_fun_initial(x,number,-1,1)
     except ValueError:pass
     else:raise AssertionError('missing B low accepted')
    y=a.simulate_fun_initial(x,number,-1,1,0) if code==55 else a.simulate_fun_initial(x,number,-1,1);assert y['function_code']==code and y['initial_high_word_signed']==expected[code] and y['input_origin']=='hypothetical' and y['runtime_value']=='unknown'
    c[code]+=1
   else:
    try:a.simulate_fun_initial(x,number,-1,1)
    except ValueError:u[code]+=1
    else:raise AssertionError(('unexpected support',code))
assert n==416 and sum(c.values())==1029 and c[70]==389 and sum(u.values())==0
print('layers',n,'supported_initial_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `a3a6fb3eaa46340c4fbf1d7b2f6bfc03ea787d3c`: 626 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Il primo gate è stato interrotto dalla chiusura della sessione senza esito Android; il secondo è partito con un file non tracciato temporaneo del compilatore, rimosso dalla build stessa. Nessun file tracciato era modificato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-q83s2lz6`. Nessuna installazione o prova fisica.
