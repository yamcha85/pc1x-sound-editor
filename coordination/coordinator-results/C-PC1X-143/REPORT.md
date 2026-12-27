# C-PC1X-143 — Modulazione del filtro f2plp

Self-review. Il compilatore usa 2 × signed(+4), poi la tabella a 0x25dbc con indice signed per +5, +7, +9 e +10. Moltiplica per otto i selettori +6, +8 e +11. Per +9 e +10 conserva la differenza e il primo valore. Il callback ordinario somma alla base il prodotto del primo ingresso di tracking per la prima word, con shift di otto, e il prodotto del secondo per la seconda word, con shift di quindici. Il primo segnale modula direttamente la base. Il controllo intermedio modula la profondità del secondo segnale. I prodotti dei segnali usano shift di quindici e word con segno. Le due immagini concordano.

Su 99 layer, i tre selettori assumono rispettivamente 13, 12 e 11 codici distinti. Nel primo layer del Program 81, la base è −1200, il primo segnale ha profondità −1700 e il secondo ha profondità iniziale zero e differenza 7200. Con gli altri ingressi nulli, il controllo intermedio da solo lascia −1200. Con controllo e secondo segnale entrambi a 16384 si ottiene 600. Con secondo segnale a −16384 si ottiene −3000. I valori sono simulazioni di word, prima dei limiti C-PC1X-137. Nessuna equivalenza con una posizione fisica della manopola o frequenza in Hz.

## Replica locale

```python
from pathlib import Path
import os,hashlib
root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
data=(root/"PC1X-153/firmware.bin").read_bytes()
old=(root/"PC1X-063/firmware.bin").read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
import json
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
from collections import Counter
blocks=[tags[82] for pr in reader.programs for tags in pr]


assert data[569858:569958]==old[570304:570404]
assert data[570114:570216]==old[570560:570662]
assert data[569858:569958].hex()=="41fa00f024c8101b4880c1fc0064121b4881d04134c0101b4880d04034c043fb01f000025dbc101b488034f102004240101be74834c0101b488034f102004240101be74834c0101b488030310200121b488132311200924034c134c04240101be74834c0"
assert data[570114:570216].hex()=="305b302c00a4c1dbe080d1c0302c00a6c1dbd0804840d0c024c8305bd1eefff04e9024c834db305bd1eefff04e9024c824db305bd1eefff04e9024c845eaffea225a205a3010c1dad0804840d2c0205a3010c1dad0804840d05a205ac1d0d0804840d2c02409"
assert data[89276:89788]==old[89276:89788]
def signed(n):
    return (n+128)%256-128
def depth(n):
    p=89532+2*signed(n)
    return int.from_bytes(data[p:p+2],"big",signed=True)
def compile_filter(b):
    return (100*signed(b[2])+signed(b[3]),2*signed(b[4]),depth(b[5]),8*b[6],
            depth(b[7]),8*b[8],depth(b[10])-depth(b[9]),depth(b[9]),8*b[11])
def word(n):
    return (n+32768)%65536-32768
def modulate(params,key,velocity,signal,control,second):
    base,k,v,_,d,_,diff,first,_=params
    scaled=word(first+word((diff*control)>>15))
    return base+((key*k)>>8)+word((velocity*v)>>15)+word((signal*d)>>15)+word((second*scaled)>>15)
values=[compile_filter(layer[80]) for program in reader.programs for layer in program if layer[80][1]==2]
assert len(values)==99
assert all(modulate(v,0,0,0,0,0)==v[0] for v in values)
assert all(abs(v[6])<=32767 for v in values)
solar=compile_filter(reader.programs[80][0][80])
print(solar)
print([modulate(solar,0,0,0,c,s) for c,s in [(0,0),(0,16384),(16384,16384),(32767,32767)]])
print([modulate(solar,0,0,0,c,0) for c in [0,16384,32767]])
print([modulate(solar,0,0,s,0,0) for s in [0,16384,32767]])
print([len(set(v[i] for v in values)) for i in [3,5,8]])
assert solar==(-1200,0,5000,968,-1700,48,7200,0,1016)
assert [modulate(solar,0,0,0,c,s) for c,s in [(0,0),(0,16384),(16384,16384),(32767,32767)]]==[-1200,-1200,600,5998]
assert all(modulate(solar,0,0,0,c,0)==-1200 for c in [0,16384,32767])
assert modulate(solar,0,0,16384,0,0)==-2050
assert modulate(solar,0,16384,0,0,0)==1300
assert modulate(solar,0,0,0,16384,-16384)==-3000
assert modulate(solar,0,0,0,32767,-32768)==-8399
print([sum(v[i]==0 for v in values) for i in [3,5,8]])
print([sum(v[i]!=0 for v in values) for i in [4,6,7]])
```

Gate documentale 3/3 PASS su 50891b8f4b2f262b2cbab7c0c99c5fd666c87f7d. Suite completa e Android NOT RUN.
