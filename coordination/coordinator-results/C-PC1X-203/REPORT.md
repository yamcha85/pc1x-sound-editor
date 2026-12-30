# C-PC1X-203 — Aggiornamento FUN 70 NONE

Self-review, nessuna revisione indipendente. La risorsa FUN 70 punta al callback OS 1.01 a 532946. Nel tratto isolato, se il callback viene eseguito con il layout di puntatori ipotizzato, scorre due puntatori e scrive zero nell'intera longword dell'uscita a 532950 senza dereferenziare i due ingressi. Otto stati precedenti sintetici differenti vengono tutti sovrascritti con zero, e il writer della cella è il medesimo codice firmware.

La scrittura iniziale zero era già verificata in C-PC1X-196. Questo controllo riguarda un aggiornamento chiamato esplicitamente nel modello: non dimostra quando il callback venga chiamato nel dispositivo, il routing successivo o il comportamento sonoro reale. Le istruzioni confrontate coincidono nell'immagine OS 2.02 ma il replay è eseguito solo per OS 1.01. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire il tratto isolato di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
z,=[z for z in records if z.family==115 and z.ident==70];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback==65536+532946
for index,initial in enumerate((0,1,0xffff,0xffff0000,0x80000000,0x7fffffff,0xffffffff,0x12345678)):
 state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM})
 pa=n.PROGRAM+0x200+4*index;pb=n.PROGRAM+0x240+4*index
 state.store(n.STREAM,4,pa);state.store(n.STREAM+4,4,pb);previous=state.store(n.STREAM+8,4,initial);state.accesses.clear()
 assert state.run(callback,lambda run,site:site==65536+532956,limit=10)==65536+532956
 assert state.read_register(machine.A3)==n.STREAM+12
 reads=[x for x in state.accesses if x.kind=='read'];assert {x.address for x in reads}=={n.STREAM,n.STREAM+4}
 writes=[x for x in state.accesses if x.kind=='write'];assert len(writes)==1 and writes[0].site==65536+532950 and writes[0].address==n.STREAM+8
 assert writes[0].value==0 and writes[0].known_bits==0xffffffff and all(state.last_writer[n.STREAM+8+i] is writes[0] for i in range(4))
 print('initial',hex(initial),'result',hex(writes[0].value),'inputs_dereferenced',False,flush=True)
print('os202_same',d[532946:532956]==o[533392:533402])

```

## Verifica

Gate metadata-only PASS 3/3 su `fda091565c316d758c6c8ce07f3e644719c984bb`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-yodmgs3w`. Otto stati sintetici PASS; dispositivo non provato.
