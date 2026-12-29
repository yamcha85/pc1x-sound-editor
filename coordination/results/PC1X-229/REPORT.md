# PC1X-229 — Simulazione FUN aritmetiche 2, 3 e 4

Il lettore locale simula la word alta iniziale delle funzioni 2, 3 e 4 per due ingressi ipotetici espliciti, usando le regole di shift e overflow verificate in C-PC1X-195. La simulazione non determina valori runtime, attivazione, word bassa, suono o modificabilità. Rifiuta selettore FUN assente o diverso dai tre supportati e valori non interi o fuori dal dominio signed 16-bit. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Esempio locale: `python -m tools.decode_pc1x_layer_firmware 81 1 --fun-arithmetic 3 -1 -1` restituisce una word alta ipotetica −2; la funzione calcola separatamente gli shift aritmetici. La CLI ha respinto una funzione diversa. Test mirati: 34 PASS. Gli input scelti non sono affermazioni sullo stato della tastiera.

## Confronto col firmware

Con input firmware locali ed esecuzione dalla radice, il seguente controllo confronta il metodo con 24 replay isolati, inclusi overflow ed estremi. Firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder)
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
  layer={'fun1':{'function_code':code}}
  assert reader.simulate_fun_arithmetic_initial(layer,1,a,b)['initial_high_word_signed']==got
  print('pair',a,b,'high',got,flush=True)
 print('os202_same',d[entry+28:stop]==o[entry+28+446:stop+446],flush=True)

```

## Verifica

Gate completo PASS 12/12 su `5b4ffddc7e445d64e9e06259390c0d5e379952fc`: 620 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-3bz6r5om`. Nessuna installazione o prova fisica.
