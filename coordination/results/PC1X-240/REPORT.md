# PC1X-240 — Aggiornamenti FUN 31, 32 e 55

Il comando `--fun-update FUN A B STATE` supporta anche FUN 31, 32 e 55 mediante replay bounded OS 1.01 in scratch. Per FUN 55 la lettura dello stato precedente è ancorata al writer scratch; la maschera dei bit noti è conservata. Gli input e lo stato sono ipotetici e l'esecuzione non prova attivazione, comportamento successivo, frequenza, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **940 blocchi FUN supportati da questo comando**: 389 sono codice 70 denominato NONE, 551 sono altri codici supportati; altri 89 blocchi sono respinti dal comando. La FUN 61 mantiene il proprio comando `--fun-step`. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 45 PASS, tre casi CLI e un rifiuto PASS, confronto con il firmware 24 casi PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 102 1 --fun-update 1 1 1 65536` restituisce le word ipotetiche 1 e 2. Ingressi e stato reali rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta 24 casi con il firmware; il secondo controlla il corpus factory.

```python
import hashlib,os
from collections import Counter
from pathlib import Path
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
family={z.ident:z for z in records if z.family==115};assert len(family)==52
from tools.pc1x_discovery.pc1x_fun_update_simulator import FunUpdateSimulator
simulator=FunUpdateSimulator(d)
reader=object.__new__(PrimaryLayerDecoder)
codes=(31,32)
pairs=((0,0),(1,0),(-1,0),(16383,16384),(16384,16384),(32767,-32768),(-32768,32767),(32767,32767))
for code in codes:
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback is not None
 for a,b in pairs:
  layer={'fun1':{'function_code':code}};want=reader.simulate_fun_initial(layer,1,a,b)
  state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
  source_a=state.store(n.PROGRAM+0x200,2,a & 0xffff);source_b=state.store(n.PROGRAM+0x204,2,b & 0xffff)
  state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204);state.store(n.STREAM+8,4,0x12345678);state.accesses.clear()
  def writes():return [x for x in state.accesses if x.kind=='write' and x.address==n.STREAM+8]
  try:state.run(callback,lambda run,site:bool(writes()),limit=60)
  except machine.ReplayStop as exc:
   print('STOP',code,a,b,exc.reason,'site',None if exc.site is None else exc.site-65536,flush=True);raise
  out=writes();assert len(out)==1 and out[0].width==4
  assert not any(x.kind=='read' and x.address==n.STREAM+8 for x in state.accesses)
  for address,source in ((n.PROGRAM+0x200,source_a),(n.PROGRAM+0x204,source_b)):
   reads=[x for x in state.accesses if x.kind=='read' and x.address==address]
   skipped=(code==70 or (address==n.PROGRAM+0x204 and ((code==41 and a<16384) or (code==42 and a>=16384))))
   if skipped:assert not reads
   else:assert len(reads)==1 and all(w is source for w in reads[0].last_writers)
  high=(out[0].value>>16)&0xffff;high=high-65536 if high>=32768 else high
  assert high==want['initial_high_word_signed'],(code,a,b,want,high)
  sim_high,sim_low,sim_known=simulator.update(code,a,b,0x12345678)
  assert (sim_high,sim_low)==(want['initial_high_word_signed'],want['initial_low_word']) and sim_known==0xffffffff
  if want['initial_low_word'] is not None:assert out[0].value & 0xffff==want['initial_low_word']
 print('function',code,'callback',callback-65536,'pairs',len(pairs),'PASS',flush=True)
print('PASS callbacks',len(codes),'pairs',len(codes)*len(pairs))

z=family[55];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback==65536+531554
cases=((0,0,0,0),(16384,16384,0,0x40000000),(32767,32767,0x7fff0000,0xfffd0002),(32767,-32768,0x80000000,0x00010000),(-32768,32767,0xffff1234,0x80000000),(12345,-23456,0x12345678,0xab3b9b28),(1,-1,0x10000,0xffff0002),(-1,1,0xffff0000,0x10002))
for a,b,initial,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
 wa=state.store(n.PROGRAM+0x200,2,a & 0xffff);wb=state.store(n.PROGRAM+0x204,2,b & 0xffff)
 state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204);previous=state.store(n.STREAM+8,4,initial);state.accesses.clear()
 assert state.run(callback,lambda run,site:site==65536+531574,limit=20)==65536+531574
 for address,source in ((n.PROGRAM+0x200,wa),(n.PROGRAM+0x204,wb),(n.STREAM+8,previous)):
  reads=[x for x in state.accesses if x.kind=='read' and x.address==address];assert len(reads)==1 and all(w is source for w in reads[0].last_writers)
 writes=[x for x in state.accesses if x.kind=='write' and x.site==65536+531572];assert len(writes)==1 and writes[0].address==n.STREAM+8
 assert writes[0].value==want and writes[0].known_bits==0xffffffff,(a,b,hex(initial),hex(want),hex(writes[0].value))
 sim_high,sim_low,sim_known=simulator.update(55,a,b,initial)
 assert ((sim_high & 0xffff)<<16 | sim_low)==want and sim_known==0xffffffff
 print('function 55','A',a,'B',b,'previous',hex(initial),'result',hex(want),flush=True)
print('os202_same',d[531554:531574]==o[532000:532020])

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
    if code==55:
     assert y['result_high_word_signed']==0 and y['result_low_word']==56216
    elif code==22:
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
assert n==416 and sum(c.values())==940 and c[70]==389 and sum(u.values())==89
print('layers',n,'supported_update_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `c9395b76d2abdb6259422f1cb7a24c4dbcb8e897`: 631 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-na4uzqc5`. Nessuna installazione o prova fisica.
