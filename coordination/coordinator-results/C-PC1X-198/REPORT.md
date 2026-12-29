# C-PC1X-198 — Regole iniziali FUN 6, 39, 42, 63 e 69

Self-review, nessuna revisione indipendente. Le cinque risorse FUN OS 1.01 identificano i rispettivi gestori iniziali. Con ingressi signed 16-bit A e B, il controllo statico e i replay isolati mostrano:

- Codice 6: calcola `(A + 2×B) / 3` con quoziente signed troncato verso zero nella word alta e resto signed nella word bassa.
- Codice 39: scrive i 32 bit bassi di `16×A×B`, senza saturazione.
- Codice 42: scrive `0x7fff0000` se almeno uno dei due ingressi è ≥16384 nel confronto signed, altrimenti zero.
- Codice 63: la word alta iniziale è B se A ≥16384, altrimenti zero. Sul ramo zero anche la word bassa è zero; sul ramo B non è determinata dai soli ingressi.
- Codice 69: la word alta iniziale è zero se A ≥16384, altrimenti B. Sul ramo zero anche la word bassa è zero; sul ramo B non è determinata dai soli ingressi.

Otto coppie sintetiche per funzione coprono segni, estremi e soglia. I rami 63/69 modificano anche un puntatore di continuazione; questi risultati non descrivono il comportamento successivo. Le istruzioni confrontate coincidono anche in OS 2.02 ma il replay è OS 1.01. Nel corpus factory compaiono rispettivamente 5, 1, 4, 7 e 4 blocchi con i codici 6, 39, 42, 63 e 69. Input, attivazione, unità fisiche e comportamento reale della tastiera non sono dimostrati. Nessun MIDI outbound, scrittura o prova fisica.

Una prima esecuzione usava per la FUN 69 un punto di arresto oltre la scrittura e si fermava su un registro ignoto; corretto il punto di arresto, 40 coppie sono passate.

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
  if code==42:assert raw & 0xffff==0 and writes[0].known_bits==0xffffffff
  print('pair',a,b,'result',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `a06d5d1b13b3f56fad2140eb30d50dece0ed8917`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-odbo1z_v`. Quaranta coppie sintetiche PASS; dispositivo non provato.
