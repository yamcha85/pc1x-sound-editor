# C-PC1X-196 — Inizializzazione FUN 22, 64 e 70

Self-review, nessuna revisione indipendente. Le risorse FUN OS 1.01 identificano i rispettivi gestori iniziali. Per ingressi signed 16-bit A e B, la funzione 64 calcola la differenza con la gestione di overflow del codice 2 e azzera il risultato se negativo: la word alta iniziale equivale a `min(32767, max(0, A−B))`. Otto coppie sintetiche coprono segni e limiti. Se il valore è negativo il firmware azzera tutta la longword; negli altri casi non si deduce la word bassa dal solo valore degli ingressi.

Le funzioni 22 e 70 scrivono inizialmente una longword zero dopo aver predisposto i puntatori delle sorgenti. Questo non dimostra che l'uscita rimanga zero dopo l'inizializzazione, né il comportamento del filtro o la disattivazione effettiva. Le due scritture confrontate coincidono in OS 2.02; replay soltanto OS 1.01. Nel corpus factory compaiono rispettivamente 88, 104 e 389 blocchi con i codici 22, 64 e 70. Gli ingressi sono ipotetici e l'attivazione, il suono e la modificabilità restano da verificare. Nessun MIDI outbound, scrittura o prova fisica.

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
 print('function',64,'a',a,'b',b,'high',got)
for code in (22,70):
 entry=entry_for(code);site=entry+26;ins=image.decode(65536+site);assert ins.mnemonic=='move.l' and ins.op_str=='#$0, (a2)+'
 state=machine.Replay(image,n.REGIONS,{machine.A2:n.VOICE});assert state.run(65536+site,lambda run,pc:pc==65536+site+ins.size,limit=2)==65536+site+ins.size
 writes=[q for q in state.accesses if q.kind=='write' and q.address==n.VOICE];assert len(writes)==1 and writes[0].value==0 and writes[0].known_bits==0xffffffff
 print('function',code,'initial32',writes[0].value,'os202_same',d[site:site+ins.size]==o[site+446:site+446+ins.size])

```

## Verifica

Gate metadata-only PASS 3/3 su `1308b14219df9fd54ebeeafd2db3bd9b88345fb7`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-verhsjfv`. Otto coppie sintetiche e due scritture zero PASS; dispositivo non provato.
