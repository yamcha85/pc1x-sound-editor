# C-PC1X-195 — Regole aritmetiche FUN 2, 3 e 4

Self-review, nessuna revisione indipendente. Le tre risorse della directory FUN OS 1.01 puntano ai rispettivi gestori iniziali. Con ingressi signed 16-bit A e B, l'esecuzione isolata e il controllo statico mostrano:

- Codice 2: A−B; overflow positivo restituisce 32767, overflow negativo restituisce −32767, mentre −32768 esatto rimane −32768.
- Codice 3: `(A >> 1) + (B >> 1)` con shift aritmetico separato. Per esempio 1 e 1 producono 0, e −1 e −1 producono −2: non è una media arrotondata dopo la somma.
- Codice 4: `(A >> 1) + B` con la stessa gestione asimmetrica degli overflow del codice 2.

Otto coppie sintetiche per funzione coprono segni, estremi e casi dispari. Si verifica la sola word alta scritta; la word bassa resta indeterminata nel contesto generale. Le istruzioni confrontate coincidono anche in OS 2.02 ma il replay è OS 1.01. I 416 layer factory includono rispettivamente 22, 14 e 8 blocchi con i codici 2, 3 e 4. Input, attivazione, unità fisiche e comportamento reale della tastiera non sono dimostrati. Nessun MIDI outbound, scrittura o prova fisica.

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
pairs=((0,0),(1,1),(-1,-1),(32767,-1),(-32768,1),(-32768,0),(32767,32767),(-32768,-32768))
expected={2:(0,0,0,32767,-32767,-32768,0,0),3:(0,0,-2,16382,-16384,-16384,32766,-32768),4:(0,1,-2,16382,-16383,-16384,32767,-32767)}
for code in (2,3,4):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big')
 stop=entry+(48 if code==2 else 40 if code==3 else 52)
 print('function',code,'entry',entry,flush=True)
 for (a,b),want in zip(pairs,expected[code]):
  state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
  state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
  assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=20)==65536+stop
  writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].width==4
  got=(writes[0].value>>16)&0xffff;got=got-65536 if got>=32768 else got
  assert got==want,(code,a,b,want,got)
  print('pair',a,b,'high',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `08bb738468207b1121fbdea83528bbe5360492d2`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-4v_f6x_m`. Ventiquattro coppie sintetiche PASS; dispositivo non provato.
