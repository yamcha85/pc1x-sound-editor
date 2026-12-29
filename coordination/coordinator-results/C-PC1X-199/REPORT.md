# C-PC1X-199 — Regole iniziali FUN 31, 32, 55 e 68

Self-review, nessuna revisione indipendente. Le quattro risorse FUN OS 1.01 identificano i rispettivi gestori iniziali. Con ingressi signed 16-bit A e B, il controllo statico e i replay isolati mostrano:

- Codici 31 e 32: la somma A+B viene riportata a 16 bit signed; per il codice 32 si aggiunge prima 16384, con lo stesso wrap a 16 bit. Sia X il valore ottenuto: il fattore è `32767−X` se X è non negativo, altrimenti `X+32768`. Il risultato iniziale è `8×X×fattore` modulo 2^32.
- Codice 68: la word alta iniziale è `max(0, min(32767, A−B)−8192)`. Se la differenza è inferiore a 8192 la longword viene azzerata; altrimenti la word bassa non è deducibile dai soli ingressi.
- Codice 55: il gestore copia quattro byte dall'indirizzo della sorgente B. Conoscere soltanto la word alta di B non basta a determinare la word bassa copiata; occorre una seconda word esplicita, senza inventarla.

Otto casi sintetici per funzione coprono segni, estremi e soglia; le istruzioni confrontate coincidono anche in OS 2.02 ma il replay è OS 1.01. Nel corpus factory compaiono rispettivamente 1, 1, 1 e 1 blocchi con i codici 31, 32, 55 e 68. Input, attivazione, unità fisiche e comportamento reale della tastiera non sono dimostrati. Nessun MIDI outbound, scrittura o prova fisica.

La prima previsione per i codici 31/32 era errata: il ramo salta il NOT per valori non negativi ma esegue comunque lo XOR successivo. Una prima correzione ha aggiunto diagnostica; la seconda ha corretto i valori attesi. Tutti i 32 casi sono poi passati; il budget di due correzioni è stato utilizzato.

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
  print('function',code,'a',a,'b',b,'raw',hex(want))
 print('os202_same',code,d[entry+28:stop]==o[entry+28+446:stop+446])
entry=entry_for(68);stop=entry+72
cases=((0,0,0),(8191,0,0),(8192,0,0),(8193,0,1),(20000,0,11808),(32767,-32768,24575),(-32768,32767,0),(32767,32767,0))
for a,b,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear();assert state.run(65536+entry+28,lambda run,site:site==65536+stop,limit=25)==65536+stop
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1
 high=(writes[0].value>>16)&0xffff;assert high==want,(a,b,want,high)
 print('function 68','a',a,'b',b,'high',high)
print('os202_same',68,d[entry+28:stop]==o[entry+28+446:stop+446])
entry=entry_for(55);ins=image.decode(65536+entry+26);assert ins.mnemonic=='move.l' and ins.op_str=='(a0), (a2)+'
for raw in (0,1,0xffff,0xffff0000,0x80000000,0x7fffffff,0xffffffff,0x12345678):
 state=machine.Replay(image,n.REGIONS,{machine.A0:n.PROGRAM,machine.A2:n.VOICE});state.store(n.PROGRAM,4,raw);state.accesses.clear()
 assert state.run(65536+entry+26,lambda run,site:site==65536+entry+28,limit=2)==65536+entry+28
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].value==raw and writes[0].known_bits==0xffffffff
 print('function 55','input32',hex(raw),'output32',hex(writes[0].value))
print('os202_same',55,d[entry+26:entry+28]==o[entry+26+446:entry+28+446])

```

## Verifica

Gate metadata-only PASS 3/3 su `0c95dc8c49715ec534565590c2b8c70bd6999143`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-wdtsejfb`. Trentadue casi sintetici PASS dopo correzioni; dispositivo non provato.
