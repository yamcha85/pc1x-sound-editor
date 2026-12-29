# C-PC1X-197 — Regole iniziali FUN 18, 37, 41 e 43

Self-review, nessuna revisione indipendente. Le quattro risorse FUN OS 1.01 identificano i rispettivi gestori iniziali. Con ingressi signed 16-bit A e B, il controllo statico e i replay isolati mostrano:

- Codice 18: la word alta è il minimo signed tra A e B.
- Codice 37: la word alta è lo XOR bit a bit delle due word.
- Codice 41: il risultato è `0x7fff0000` se entrambi gli ingressi sono almeno 16384; altrimenti è zero.
- Codice 43: il risultato è `0x7fff0000` se B è maggiore o uguale ad A nel confronto signed; altrimenti è zero.

Otto coppie sintetiche per funzione coprono segni, estremi, uguaglianza e soglia. Per 18 e 37 la word bassa resta indeterminata nel contesto generale; per 41 e 43 entrambe le word sono definite dalla scrittura. Le istruzioni confrontate coincidono anche in OS 2.02 ma il replay è OS 1.01. Nel corpus factory compaiono rispettivamente 34, 11, 22 e 16 blocchi con i codici 18, 37, 41 e 43. Input, attivazione, unità fisiche e comportamento reale della tastiera non sono dimostrati. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire i tratti isolati di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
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
  if code in (41,43):assert writes[0].value & 0xffff==0 and writes[0].known_bits==0xffffffff
  print('pair',a,b,'high',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `0d91c17d727aa095a393d9a9beb7612e76bd507b`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-0u37usoc`. Trentadue coppie sintetiche PASS; dispositivo non provato.
