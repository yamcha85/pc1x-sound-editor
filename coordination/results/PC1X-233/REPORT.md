# PC1X-233 — Simulazione FUN divisione, prodotto e soglie

Il comando `--fun-simulate` supporta anche le funzioni iniziali 6, 39, 42, 63 e 69, con divisione signed, wraparound e soglie verificati in C-PC1X-198. La word bassa è esplicitata solo se dimostrata; nel caso del resto signed è riportata come word non segnata. Gli input sono ipotetici e il risultato non prova attivazione, comportamento successivo, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **1.021 blocchi FUN con simulazione iniziale**: 389 sono codice 70 denominato NONE, 632 sono altri codici supportati; altri 8 blocchi hanno codici non supportati e vengono respinti. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 38 PASS, cinque casi CLI e un rifiuto fuori dominio PASS, confronto con il firmware 40 casi PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 91 1 --fun-simulate 3 -1 0` restituisce una word alta iniziale ipotetica 0 e word bassa 65535, rappresentazione a 16 bit del resto −1. I valori reali delle sorgenti rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta 40 casi con il firmware; il secondo controlla il corpus factory.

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
arith=((0,0),(1,0),(-1,0),(1,1),(-1,-1),(32767,32767),(-32768,-32768),(32767,-32768))
threshold=((0,0),(16383,16384),(16384,16383),(16384,16384),(-32768,32767),(32767,-32768),(32767,32767),(-1,-1))
pairs={6:arith,39:arith,42:threshold,63:threshold,69:threshold}
# For 6 and 39 values are full unsigned 32-bit words; others are signed high words.
expected={6:(0x00000000,0x00000001,0x0000ffff,0x00010000,0xffff0000,0x7fff0000,0x80000000,0xd5550000),39:(0,0,0,0x10,0x10,0xfff00010,0,0x80000),42:(0,32767,32767,32767,32767,32767,32767,0),63:(0,0,16383,16384,0,-32768,32767,0),69:(0,16384,0,0,32767,0,0,-1)}
ends={6:46,39:36,42:54,63:52,69:52}
for code in (6,39,42,63,69):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');stop=entry+ends[code]
 print('function',code,'entry',entry,flush=True)
 for (a,b),want in zip(pairs[code],expected[code]):
  regs={machine.D0:(0 if code in (63,69) else a & 0xffff),machine.D0+1:(a & 0xffff if code in (63,69) else 0),machine.A0:n.PROGRAM,machine.A2:n.VOICE+0x100}
  state=machine.Replay(image,n.REGIONS,regs);state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
  assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=25)==65536+stop
  writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE+0x100];assert len(writes)==1 and writes[0].width==4
  raw=writes[0].value;high=(raw>>16)&0xffff;high=high-65536 if high>=32768 else high
  got=raw if code in (6,39) else high
  assert got==want,(code,a,b,want,got)
  sim=reader.simulate_fun_initial({'fun1':{'function_code':code}},1,a,b)
  assert sim['initial_high_word_signed']==high
  if sim['initial_low_word'] is not None:assert sim['initial_low_word']==raw & 0xffff
  if code==42:assert raw & 0xffff==0 and writes[0].known_bits==0xffffffff
  print('pair',a,b,'result',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();expected={1:0,2:-2,3:-1,4:0,9:-1,22:0,61:0,64:0,70:0,18:-1,37:-2,41:0,43:32767,6:0,39:-1,42:0,63:0,69:1};n=0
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
assert n==416 and sum(c.values())==1021 and c[70]==389 and sum(u.values())==8
print('layers',n,'supported_initial_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `1d96eb693af9ae7629a2329dc99702101a160594`: 624 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-c1gha0az`. Nessuna installazione o prova fisica.
