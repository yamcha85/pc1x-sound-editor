# PC1X-232 — Simulazione FUN confronto e bitwise

Il comando `--fun-simulate` supporta anche le funzioni iniziali 18, 37, 41 e 43, con confronto signed, XOR a 16 bit e word bassa distinta secondo l'evidenza C-PC1X-197. Gli input sono ipotetici e il risultato non prova attivazione, comportamento successivo, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **1.000 blocchi FUN con simulazione iniziale**: 389 sono codice 70 denominato NONE, 611 sono altri codici supportati; altri 29 blocchi hanno codici non supportati e vengono respinti. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 37 PASS, quattro casi CLI e un rifiuto fuori dominio PASS, confronto con il firmware 32 casi PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 1 1 --fun-simulate 4 10 -10` restituisce una word alta iniziale ipotetica −10. I valori reali delle sorgenti rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta 32 casi con il firmware; il secondo controlla il corpus factory.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder)
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
family={z.ident:z for z in records if z.family==115};assert len(family)==52
pairs=((0,0),(1,1),(-1,1),(16383,16384),(16384,16384),(-32768,32767),(32767,-32768),(32767,32767))
expected={18:(0,1,-1,16383,16384,-32768,-32768,32767),37:(0,0,-2,32767,0,-1,-1,0),41:(0,0,0,0,32767,0,0,32767),43:(32767,32767,32767,32767,32767,32767,0,32767)}
ends={18:40,37:36,41:54,43:46}
for code in (18,37,41,43):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');stop=entry+ends[code]
 print('function',code,'entry',entry,flush=True)
 for (a,b),want in zip(pairs,expected[code]):
  state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
  state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
  assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=20)==65536+stop
  writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].width==4
  got=(writes[0].value>>16)&0xffff;got=got-65536 if got>=32768 else got
  assert got==want,(code,a,b,want,got)
  layer={'fun1':{'function_code':code}}
  sim=reader.simulate_fun_initial(layer,1,a,b)
  assert sim['initial_high_word_signed']==got
  assert sim['initial_low_word']==(0 if code in (41,43) else None)
  if code in (41,43):assert writes[0].value & 0xffff==0 and writes[0].known_bits==0xffffffff
  print('pair',a,b,'high',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();expected={1:0,2:-2,3:-1,4:0,9:-1,22:0,61:0,64:0,70:0,18:-1,37:-2,41:0,43:32767};n=0
for pi,p in enumerate(a.programs,1):
 for li,_ in enumerate(p,1):
  x=a.decode(pi,li);n+=1
  for number in range(1,5):
   code=x[f'fun{number}'].get('function_code')
   if code is None:continue
   if code in expected:
    y=a.simulate_fun_initial(x,number,-1,1);assert y['function_code']==code and y['initial_high_word_signed']==expected[code] and y['input_origin']=='hypothetical' and y['runtime_value']=='unknown'
    c[code]+=1
   else:
    try:a.simulate_fun_initial(x,number,-1,1)
    except ValueError:u[code]+=1
    else:raise AssertionError(('unexpected support',code))
assert n==416 and sum(c.values())==1000 and c[70]==389 and sum(u.values())==29
print('layers',n,'supported_initial_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `0d1bab7c7255c0fc07542754f5374453228c4507`: 623 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-22nu3rip`. Nessuna installazione o prova fisica.
