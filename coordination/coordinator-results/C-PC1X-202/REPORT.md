# C-PC1X-202 — Aggiornamento FUN 22 lowpass

Self-review, nessuna revisione indipendente. La risorsa FUN 22 punta al callback OS 1.01 a 532060. Nel tratto isolato il callback legge il primo ingresso A, il secondo B e la word alta signed dello stato precedente S. Calcola `D = B − high(S)` con overflow positivo portato a 32767 e overflow negativo a −32767; quindi scrive `(S + 2×A×D) mod 2^32` nella stessa longword dello stato. Il controllo ancora la lettura dello stato al writer sintetico e verifica che la scrittura avvenga nella stessa cella.

Otto casi sintetici includono segni opposti, overflow della differenza, wrap dell'accumulatore e word bassa precedente non zero. Le istruzioni confrontate coincidono nell'immagine OS 2.02 ma il replay è eseguito solo per OS 1.01. Gli ingressi e lo stato sono ipotetici, e l'esecuzione isolata presume puntatori validi e callback attivo. Non sono dimostrate l'origine dei segnali, la frequenza in Hz, la risposta sonora o la modificabilità. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire il tratto isolato di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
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
 print('A',a,'B',b,'previous',hex(initial),'result',hex(want),flush=True)
print('os202_same',d[532060:532088]==o[532506:532534])

```

## Verifica

Gate metadata-only PASS 3/3 su `076b9ad2d95139c3c8ecc52bf491daec68ce4f56`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-zfmmplgf`. Otto casi sintetici PASS; dispositivo non provato.
