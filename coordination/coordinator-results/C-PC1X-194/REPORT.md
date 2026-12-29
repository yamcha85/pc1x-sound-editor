# C-PC1X-194 — Regola iniziale della FUN 9

Self-review, nessuna revisione indipendente. Il gestore iniziale FUN 9 raggiunto nel modello del Program 25 layer 2 esegue `MULS.W` su due ingressi signed 16-bit, raddoppia il prodotto con `ADD.L` e scrive i 32 bit risultanti. La scrittura conserva i 32 bit bassi del prodotto raddoppiato; non è una moltiplicazione con saturazione. Per esempio, −32768 × −32768 produce `0x80000000` dopo il raddoppio. Le due word risultanti sono quindi note nello scenario di input completamente noti.

Otto coppie sintetiche, con segni diversi e limite di overflow, sono state verificate eseguendo isolatamente il tratto OS 1.01 e confrontando i risultati con valori precalcolati. La sequenza confrontata coincide nell'immagine OS 2.02 ma il replay è eseguito solo per OS 1.01. L'attivazione del layer nel caso collegato usa un selettore ipotetico in C-PC1X-193; non dimostra lo stato o il suono della tastiera, la scala fisica o la modificabilità. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire il tratto isolato di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,())
cases=((0,0,0x00000000),(32767,32767,0x7ffe0002),(32767,-32768,0x80010000),(-32768,-32768,0x80000000),(-1,1,0xfffffffe),(-16384,16384,0xe0000000),(16384,16384,0x20000000),(12345,-23456,0xdd7b32c0))
for a,b,expected in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
 assert state.run(65536+529382,lambda run,site:site==65536+529388,limit=20)==65536+529388
 writes=[q for q in state.accesses if q.kind=='write' and q.site==65536+529386];assert len(writes)==1 and writes[0].address==n.VOICE
 assert writes[0].known_bits==0xffffffff and writes[0].value==expected,(a,b,hex(expected),hex(writes[0].value))
 print('a',a,'b',b,'raw',hex(writes[0].value))
print('os202_same_slice',d[529382:529388]==o[529828:529834])

```

## Verifica

Gate metadata-only PASS 3/3 su `6c5cee9e992cf387a0a9cb77dd0942e586d76cd7`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-egy11uzr`. Otto coppie sintetiche PASS; dispositivo non provato.
