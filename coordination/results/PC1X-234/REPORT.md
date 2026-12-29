# PC1X-234 — Simulazione FUN non lineari e sorgente lunga

Il comando `--fun-simulate` supporta anche le funzioni iniziali 31, 32, 55 e 68, con wraparound e soglie verificati in C-PC1X-199. Per la funzione 55 è obbligatorio fornire `--fun-b-low` con la word bassa della sorgente B: il comando rifiuta l'assenza di tale dato e il suo uso con funzioni diverse. Gli input sono ipotetici e il risultato non prova attivazione, comportamento successivo, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **1.025 blocchi FUN con simulazione iniziale**, incluso un blocco funzione 55 che richiede la word aggiuntiva: 389 sono codice 70 denominato NONE, 636 sono altri codici supportati; altri 4 blocchi hanno codici non supportati e vengono respinti. Senza la word aggiuntiva la funzione 55 viene respinta. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 39 PASS, quattro casi CLI e due rifiuti PASS, confronto con il firmware 32 casi PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 102 1 --fun-simulate 1 0 -1 --fun-b-low 4660` restituisce le word iniziali ipotetiche −1 e 4660. I valori reali delle sorgenti rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta 32 casi con il firmware; il secondo controlla il corpus factory e il rifiuto della word mancante.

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
def entry_for(code):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');return q+int.from_bytes(d[q:q+2],'big')
pairs=((0,0),(1,0),(-1,0),(32767,-32768),(-32768,32767),(32767,32767),(-32768,-32768),(16384,8192))
expected={31:(0,0x3fff0,0xfffc0008,0xfffc0008,0xfffc0008,0xfff80020,0,0x5ffd0000),32:(0x7ffe0000,0x7ffdfff0,0x7ffe0000,0x7ffe0000,0x7ffe0000,0x7ffdfff0,0x7ffe0000,0xa0000000)}
for code in (31,32):
 entry=entry_for(code);stop=entry+(46 if code==31 else 50)
 for (a,b),want in zip(pairs,expected[code]):
  state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
  state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear();assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=25)==65536+stop
  writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1
  print('CHECK',code,a,b,hex(want),hex(writes[0].value),hex(writes[0].known_bits),flush=True)
  assert writes[0].value==want and writes[0].known_bits==0xffffffff
  sim=reader.simulate_fun_initial({'fun1':{'function_code':code}},1,a,b)
  assert ((sim['initial_high_word_signed'] & 0xffff)<<16 | sim['initial_low_word'])==want
  print('function',code,'a',a,'b',b,'raw',hex(want))
 print('os202_same',code,d[entry+28:stop]==o[entry+28+446:stop+446])
entry=entry_for(68);stop=entry+72
cases=((0,0,0),(8191,0,0),(8192,0,0),(8193,0,1),(20000,0,11808),(32767,-32768,24575),(-32768,32767,0),(32767,32767,0))
for a,b,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear();assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=25)==65536+stop
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1
 high=(writes[0].value>>16)&0xffff;assert high==want,(a,b,want,high)
 sim=reader.simulate_fun_initial({'fun1':{'function_code':68}},1,a,b)
 assert sim['initial_high_word_signed']==high
 if sim['initial_low_word'] is not None:assert sim['initial_low_word']==writes[0].value & 0xffff
 print('function 68','a',a,'b',b,'high',high)
print('os202_same',68,d[entry+28:stop]==o[entry+28+446:stop+446])
entry=entry_for(55);ins=image.decode(65536+entry+26);assert ins.mnemonic=='move.l' and ins.op_str=='(a0), (a2)+'
for raw in (0,1,0xffff,0xffff0000,0x80000000,0x7fffffff,0xffffffff,0x12345678):
 state=machine.Replay(image,n.REGIONS,{machine.A0:n.PROGRAM,machine.A2:n.VOICE});state.store(n.PROGRAM,4,raw);state.accesses.clear()
 assert state.run(65536+entry+26,lambda run,site:site==65536+entry+28,limit=2)==65536+entry+28
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].value==raw and writes[0].known_bits==0xffffffff
 b=raw>>16;b=b-65536 if b>=32768 else b
 sim=reader.simulate_fun_initial({'fun1':{'function_code':55}},1,0,b,raw & 0xffff)
 assert ((sim['initial_high_word_signed'] & 0xffff)<<16 | sim['initial_low_word'])==raw
 print('function 55','input32',hex(raw),'output32',hex(writes[0].value))
print('os202_same',55,d[entry+26:entry+28]==o[entry+26+446:entry+28+446])

```

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();expected={1:0,2:-2,3:-1,4:0,9:-1,22:0,61:0,64:0,70:0,18:-1,37:-2,41:0,43:32767,6:0,39:-1,42:0,63:0,69:1,31:0,32:32766,55:1,68:0};n=0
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
assert n==416 and sum(c.values())==1025 and c[70]==389 and sum(u.values())==4
print('layers',n,'supported_initial_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `542af6babb02926a420677440bbb5c0685f6d054`: 625 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-sgrf_nqq`. Nessuna installazione o prova fisica.
