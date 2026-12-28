# C-PC1X-191 — Regola di somma FUN 1 nel firmware

Self-review, nessuna revisione indipendente. Il gestore OS 1.01 della FUN codice 1 somma due word con segno e scrive il risultato nella word alta della cella FUN. Se la somma eccede 32767 scrive 32767; se è inferiore a −32768 scrive −32767; negli altri casi conserva la somma, incluso −32768 esatto. L'asimmetria è importante: un clamp generico a [−32767, 32767] non riproduce il caso −32768 + 0. La word bassa non è stabilita da questa regola.

Otto coppie sintetiche, fra cui i due overflow e il confine negativo esatto, sono state verificate eseguendo isolatamente il tratto firmware e confrontandolo con i risultati attesi. La sequenza di istruzioni coincide nella porzione confrontata OS 2.02; non è stato eseguito un replay OS 2.02. Il Program 122 layer 2 usa la funzione 1 e la sorgente A 66, come verificato in C-PC1X-190. L'esempio 4660 + (−1705) produce 2955 nel modello; entrambi sono ingressi ipotetici, non valori runtime della tastiera. Nessuna prova del risultato acustico, della scala fisica o della modificabilità. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire il tratto isolato di OS 1.01 e confrontare otto risultati. I file firmware restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,())
cases=((4660,0,4660),(4660,-1705,2955),(32767,1,32767),(-32768,-1,-32767),(-32768,0,-32768),(-32767,0,-32767),(32767,0,32767),(10000,-20000,-10000))
for a,b,expected in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
 assert state.run(65536+528578,lambda run,site:site==65536+528598,limit=20)==65536+528598
 writes=[q for q in state.accesses if q.kind=='write' and q.site==65536+528596];assert len(writes)==1 and writes[0].address==n.VOICE
 result=(writes[0].value>>16)&0xffff;result=result-65536 if result>=32768 else result
 assert result==expected,(a,b,expected,result)
 print('a',a,'b',b,'result',result)
print('os202_same_slice',d[528578:528598]==o[529024:529044])

```

## Verifica

Gate metadata-only PASS 3/3 su `66cd9c4e85fc5174c9455fe7c2b45eeda91ec7b8`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-3xwnqqd3`. Otto coppie sintetiche PASS; dispositivo non provato.
