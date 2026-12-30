# PC1X-239 — Aggiornamenti FUN 20 e 22 nel comando unificato

Il comando `--fun-update FUN A B STATE` supporta anche FUN 20 e 22 con input e stato precedente ipotetici. Per FUN 20 usa l'equivalenza verificata in C-PC1X-205 con il gestore iniziale isolato e lascia ignota la word bassa; per FUN 22 usa la regola di accumulo verificata in C-PC1X-202. Le opzioni precedenti restano disponibili. La simulazione non prova attivazione, comportamento successivo, frequenza, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **937 blocchi FUN supportati da questo comando**: 389 sono codice 70 denominato NONE, 548 sono altri codici supportati; altri 92 blocchi sono respinti dal comando. La FUN 61 mantiene il proprio comando `--fun-step`. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 45 PASS, due casi CLI e due rifiuti PASS; il confronto FUN 20 include 32 slot, 80 intervalli B e 23.296 replay bounded; FUN 22 include otto casi sintetici.

Esempio: `python -m tools.decode_pc1x_layer_firmware 30 2 --fun-update 1 16384 16384 0` restituisce una word alta ipotetica 8192 e una word bassa 0. Ingressi e stato reali rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta la FUN 20, il secondo la FUN 22 e il terzo controlla il corpus factory.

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
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery.pc1x_fun20_simulator import Fun20Simulator
reader=object.__new__(PrimaryLayerDecoder);reader._fun20_simulator=Fun20Simulator(d)
from capstone import m68k as m
assert hashlib.sha256(o).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert len(writes)==32
initial_ins=image.decode(65536+entry);callback=cpu.absolute_operand(initial_ins,initial_ins.operands[0]);assert callback==65536+533772
selector=((533778,'move.b','(a1), d1'),(533780,'ext.w','d1'),(533782,'asr.w','#$1, d1'),(533784,'andi.w','#$fffc, d1'),(533788,'addi.w','#$fad0, d1'),(533792,'movea.l','(a5, d1.w), a0'),(533796,'jsr','(a0)'))
for site,mnemonic,operands in selector:
 ins=image.decode(65536+site);assert (ins.mnemonic,ins.op_str)==(mnemonic,operands)
for a in range(-32768,32768):
 high=(a & 0xffff)>>8;high=high-256 if high>=128 else high
 word=(high>>1)&0xfffc;offset=(word+0xfad0)&0xffff;offset=offset-65536 if offset>=32768 else offset
 assert (offset+0x570)//4==16+a//2048 and (offset+0x570)%4==0
print('all_update_a_slots',65536,flush=True)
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
  a=slot*2048-32768
  regs={machine.A5:n.GLOBALS,machine.A3:n.STREAM,machine.SP:n.STACK}
  update=state.fork(registers=regs)
  wa=update.store(n.PROGRAM+0x200,2,a & 0xffff);wb=update.store(n.PROGRAM+0x204,2,b & 0xffff)
  update.store(n.STREAM,4,n.PROGRAM+0x200);update.store(n.STREAM+4,4,n.PROGRAM+0x204);update.store(n.STREAM+8,4,0x12345678);update.accesses.clear()
  def output():return [q for q in update.accesses if q.kind=='write' and q.address==n.STREAM+8]
  update.run(callback,lambda _,site:bool(output()),limit=120)
  pp=[q for q in update.accesses if q.kind=='read' and q.site==65536+533792]
  assert len(pp)==1 and pp[0].address==n.GLOBALS-0x570+4*slot and all(w is writes[slot] for w in pp[0].last_writers)
  ra=[q for q in update.accesses if q.kind=='read' and q.address==n.PROGRAM+0x200]
  rb=[q for q in update.accesses if q.kind=='read' and q.address==n.PROGRAM+0x204]
  assert len(ra)==len(rb)==1 and all(w is wa for w in ra[0].last_writers) and all(w is wb for w in rb[0].last_writers)
  result=output();assert len(result)==1 and result[0].known_bits & 0xffff0000==0xffff0000
  assert signed16(result[0].value>>16)==want
  sim=reader.simulate_fun_update({'fun1':{'function_code':20}},1,a,b,0x12345678)
  assert sim['result_high_word_signed']==want and sim['result_low_word'] is None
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
print('PASS callbacks',32,'callback_replays',32*len(samples),'update_replays',32*len(samples),'full_controls',256,flush=True)

```

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder);layer={'fun1':{'function_code':22}}
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
z,=[z for z in records if z.family==115 and z.ident==22];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback==65536+532060
cases=((0,0,0,0),(16384,16384,0,0x20000000),(32767,32767,0,0x7ffe0002),(32767,-32768,0x7fff0000,0x0000fffe),(32767,32767,0x80000000,0xfffe0002),(-32768,32767,0,0x80010000),(-32768,-32768,0xffff1234,0x7ffe1234),(12345,-23456,0x12345678,0xe8d3ee10))
for a,b,initial,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
 state.store(n.PROGRAM+0x200,2,a & 0xffff);state.store(n.PROGRAM+0x204,2,b & 0xffff)
 state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204)
 previous=state.store(n.STREAM+8,4,initial);state.accesses.clear()
 assert state.run(callback,lambda run,site:site==65536+532088,limit=30)==65536+532088
 reads=[x for x in state.accesses if x.kind=='read' and x.site==65536+532066];assert len(reads)==1 and reads[0].address==n.STREAM+8 and all(w is previous for w in reads[0].last_writers)
 writes=[x for x in state.accesses if x.kind=='write' and x.site==65536+532086];assert len(writes)==1 and writes[0].address==n.STREAM+8
 assert writes[0].value==want and writes[0].known_bits==0xffffffff,(a,b,hex(initial),hex(want),hex(writes[0].value))
 sim=reader.simulate_fun_update(layer,1,a,b,initial)
 assert ((sim['result_high_word_signed'] & 0xffff)<<16 | sim['result_low_word'])==want and sim['result_known_bits']==0xffffffff
 print('A',a,'B',b,'previous',hex(initial),'result',hex(want),flush=True)
print('os202_same',d[532060:532088]==o[532506:532534])

```

```python
import os
from pathlib import Path
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery.pc1x_fun_update_simulator import SUPPORTED
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();n=0
for program,parts in enumerate(a.programs,1):
 for layer,_ in enumerate(parts,1):
  x=a.decode(program,layer);n+=1
  for number in range(1,5):
   code=x[f'fun{number}'].get('function_code')
   if code is None:continue
   if code in SUPPORTED or code in (20,22):
    y=a.simulate_fun_update(x,number,-1,1,0x12345678)
    if code==22:
     step=a.simulate_fun22_step(x,number,-1,1,0x12345678)
     assert y['result_high_word_signed']==step['result_high_word_signed'] and y['result_low_word']==step['result_low_word']
    else:
     initial=a.simulate_fun_initial(x,number,-1,1)
     assert y['result_high_word_signed']==initial['initial_high_word_signed']
     if initial['initial_low_word'] is not None:assert y['result_low_word']==initial['initial_low_word']
    assert y['input_origin']=='hypothetical' and y['runtime_value']=='unknown'
    c[code]+=1
   else:
    try:a.simulate_fun_update(x,number,-1,1,0x12345678)
    except ValueError:u[code]+=1
    else:raise AssertionError(('unexpected support',code))
assert n==416 and sum(c.values())==937 and c[70]==389 and sum(u.values())==92
print('layers',n,'supported_update_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `9de056cf58ff06a7add0846bd8b46fb1231058ab`: 631 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-01ptrkl3`. Nessuna installazione o prova fisica.
