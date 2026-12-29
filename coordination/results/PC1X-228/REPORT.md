# PC1X-228 — Simulazione del prodotto FUN 9

Il lettore locale può simulare le due word iniziali della FUN codice 9 per due ingressi ipotetici espliciti, usando il prodotto signed raddoppiato modulo 2^32 verificato in C-PC1X-194. La simulazione non determina valori runtime, attivazione, suono o modificabilità. Rifiuta selettore FUN assente o diverso da 9 e valori non interi o fuori dal dominio signed 16-bit. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Esempio locale: `python -m tools.decode_pc1x_layer_firmware 25 2 --fun-product 1 -32768 -32768` restituisce word alta −32768 e word bassa 0 per input ipotetici. Il comando con 32768 come ingresso è stato respinto. Test mirati: 33 PASS. Gli input scelti non sono affermazioni sullo stato della tastiera.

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
reader=object.__new__(PrimaryLayerDecoder);layer={'fun1':{'function_code':9}}
cases=((0,0,0x00000000),(32767,32767,0x7ffe0002),(32767,-32768,0x80010000),(-32768,-32768,0x80000000),(-1,1,0xfffffffe),(-16384,16384,0xe0000000),(16384,16384,0x20000000),(12345,-23456,0xdd7b32c0))
for a,b,expected in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
 assert state.run(65536+529382,lambda run,site:site==65536+529388,limit=20)==65536+529388
 writes=[q for q in state.accesses if q.kind=='write' and q.site==65536+529386];assert len(writes)==1 and writes[0].address==n.VOICE
 assert writes[0].known_bits==0xffffffff and writes[0].value==expected,(a,b,hex(expected),hex(writes[0].value))
 result=reader.simulate_fun9_initial(layer,1,a,b)
 assert ((result['initial_high_word_signed'] & 0xffff)<<16 | result['initial_low_word'])==expected
 print('a',a,'b',b,'raw',hex(writes[0].value))
print('os202_same_slice',d[529382:529388]==o[529828:529834])

```

## Verifica

Gate completo PASS 12/12 su `c9d46e5959b830a9610339416744f5213d45ba91`: 619 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-k5do1agd`. Nessuna installazione o prova fisica.
