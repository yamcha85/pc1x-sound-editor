# PC1X-230 — Simulazione iniziale FUN 22, 64 e 70

Il lettore locale simula il risultato iniziale delle funzioni 22, 64 e 70 per due ingressi ipotetici espliciti, usando le regole verificate in C-PC1X-196. Per le funzioni 22 e 70 entrambe le word iniziali sono zero; per la 64 la word bassa è nota zero solo quando il ramo negativo azzera l'intera longword, altrimenti rimane ignota. La simulazione non determina valori runtime, attivazione, comportamento successivo, suono o modificabilità. Rifiuta selettore FUN assente o diverso dai tre supportati e valori non interi o fuori dal dominio signed 16-bit. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Esempio locale: `python -m tools.decode_pc1x_layer_firmware 1 1 --fun-initial-extra 1 10000 -20000` restituisce una word alta ipotetica 30000 e word bassa sconosciuta. La CLI ha respinto un ingresso fuori dominio. Test mirati: 35 PASS. Gli input scelti non sono affermazioni sullo stato della tastiera.

## Confronto col firmware

Con input firmware locali ed esecuzione dalla radice, il seguente controllo confronta il metodo con otto replay della FUN 64 e due scritture iniziali zero. Firmware e dump restano locali.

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
def entry_for(code):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');return q+int.from_bytes(d[q:q+2],'big')
entry=entry_for(64);assert entry==536544
cases=((0,0,0),(0,-1,1),(-1,0,0),(32767,0,32767),(-32768,0,0),(32767,-32768,32767),(-32768,32767,0),(10000,-20000,30000))
for a,b,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.D0:a & 0xffff,machine.D0+1:0,machine.A0:n.PROGRAM,machine.A2:n.VOICE})
 state.store(n.PROGRAM,2,b & 0xffff);state.accesses.clear()
 assert state.run(65536+entry+28,lambda run,site:site==65536+entry+54,limit=20)==65536+entry+54
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].width==4
 got=(writes[0].value>>16)&0xffff;got=got-65536 if got>=32768 else got
 assert got==want,(a,b,want,got)
 result=reader.simulate_fun_initial_extra({'fun1':{'function_code':64}},1,a,b)
 assert result['initial_high_word_signed']==got
 if result['initial_low_word'] is not None:assert result['initial_low_word']==writes[0].value & 0xffff
 print('function',64,'a',a,'b',b,'high',got)
for code in (22,70):
 entry=entry_for(code);site=entry+26;ins=image.decode(65536+site);assert ins.mnemonic=='move.l' and ins.op_str=='#$0, (a2)+'
 state=machine.Replay(image,n.REGIONS,{machine.A2:n.VOICE});assert state.run(65536+site,lambda run,pc:pc==65536+site+ins.size,limit=2)==65536+site+ins.size
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].value==0 and writes[0].known_bits==0xffffffff
 result=reader.simulate_fun_initial_extra({'fun1':{'function_code':code}},1,32767,-32768)
 assert result['initial_high_word_signed']==0 and result['initial_low_word']==0
 print('function',code,'initial32',writes[0].value,'os202_same',d[site:site+ins.size]==o[site+446:site+446+ins.size])

```

## Verifica

Gate completo PASS 12/12 su `dc5d459978b09ff627ad67210e9674233b86731b`: 621 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-849wp428`. Nessuna installazione o prova fisica.
