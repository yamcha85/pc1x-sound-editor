# PC1X-236 — Simulazione aggiornamento FUN 22

Il lettore locale offre `--fun-lowpass-step FUN A B STATE`, che simula un aggiornamento della FUN 22 con ingressi signed 16-bit e stato precedente unsigned 32-bit esplicitamente ipotetici. Restituisce accumulatore e word risultanti, applicando la saturazione e il wrap verificati in C-PC1X-202. Rifiuta selettore FUN assente o diverso da 22 e valori fuori dominio. La simulazione non determina attivazione, frequenza, valori runtime, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Esempio locale: `python -m tools.decode_pc1x_layer_firmware 30 2 --fun-lowpass-step 1 16384 16384 0` restituisce un accumulatore ipotetico di 536870912. La CLI ha respinto uno stato fuori dominio e una funzione diversa. Test mirati 41 PASS, inclusi i confini di saturazione; gli input scelti non sono affermazioni sullo stato della tastiera.

## Confronto col firmware

Con input firmware locali ed esecuzione dalla radice, il seguente controllo confronta il metodo con otto replay isolati, inclusi overflow e word bassa precedente non zero. Firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder);layer={'fun1':{'function_code':22}}
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
z,=[z for z in records if z.family==115 and z.ident==22];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback==65536+532060
cases=((0,0,0,0),(16384,16384,0,0x20000000),(32767,32767,0,0x7ffe0002),(32767,-32768,0x7fff0000,0x0000fffe),(32767,32767,0x80000000,0xfffe0002),(-32768,32767,0,0x80010000),(-32768,-32768,0xffff1234,0x7ffe1234),(12345,-23456,0x12345678,0xe8d3ee10))
for a,b,initial,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
 state.store(n.PROGRAM+0x200,2,a & 0xffff);state.store(n.PROGRAM+0x204,2,b & 0xffff)
 state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204)
 previous=state.store(n.STREAM+8,4,initial);state.accesses.clear()
 assert state.run(callback,lambda run,site:site==65536+532088,limit=30)==65536+532088
 reads=[x for x in state.accesses if x.kind=='read' and x.site==65536+532066];assert len(reads)==1 and reads[0].address==n.STREAM+8 and all(w is previous for w in reads[0].last_writers)
 writes=[x for x in state.accesses if x.kind=='write' and x.site==65536+532086];assert len(writes)==1 and writes[0].address==n.STREAM+8
 assert writes[0].value==want and writes[0].known_bits==0xffffffff,(a,b,hex(initial),hex(want),hex(writes[0].value))
 assert reader.simulate_fun22_step(layer,1,a,b,initial)['result_accumulator']==want
 print('A',a,'B',b,'previous',hex(initial),'result',hex(want),flush=True)
print('os202_same',d[532060:532088]==o[532506:532534])

```

## Verifica

Gate completo PASS 12/12 su `d2b64ed46e7d5f1979a5142dee807da1b759e76c`: 627 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-whcdp38n`. Nessuna installazione o prova fisica.
