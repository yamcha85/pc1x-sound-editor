# PC1X-227 — Simulazione della somma FUN 1

Il lettore locale può simulare la word alta iniziale della FUN codice 1 per due ingressi ipotetici espliciti. La regola include l'asimmetria del limite negativo verificata in C-PC1X-191. La simulazione non determina valori runtime, attivazione, word bassa, suono o modificabilità. Rifiuta selettore FUN assente o diverso da 1 e valori non interi o fuori dal dominio signed 16-bit. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Esempio locale: `python -m tools.decode_pc1x_layer_firmware 122 2 --fun-sum 1 4660 -1705` restituisce una word alta ipotetica 2955. Il comando con 32768 come ingresso è stato respinto. Test mirati: 32 PASS. Gli input scelti non sono affermazioni sullo stato della tastiera.

## Confronto col firmware

Con input firmware locali ed esecuzione dalla radice, il seguente controllo confronta il metodo con otto replay isolati, inclusi overflow ed estremi. Firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,())
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder);layer={'fun1':{'function_code':1}}
cases=((4660,0,4660),(4660,-1705,2955),(32767,1,32767),(-32768,-1,-32767),(-32768,0,-32768),(-32767,0,-32767),(32767,0,32767),(10000,-20000,-10000))
for a,b,expected in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
 assert state.run(65536+528578,lambda run,site:site==65536+528598,limit=20)==65536+528598
 writes=[q for q in state.accesses if q.kind=='write' and q.site==65536+528596];assert len(writes)==1 and writes[0].address==n.VOICE
 result=(writes[0].value>>16)&0xffff;result=result-65536 if result>=32768 else result
 assert result==expected,(a,b,expected,result)
 assert reader.simulate_fun1_initial(layer,1,a,b)['initial_high_word_signed']==result
 print('a',a,'b',b,'result',result)
print('os202_same_slice',d[528578:528598]==o[529024:529044])

```

## Verifica

Gate completo PASS 12/12 su `9ef4f70a8369fd0f8ab6bfe4005a38e58729f106`: 618 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-mo4na040`. Nessuna installazione o prova fisica.
