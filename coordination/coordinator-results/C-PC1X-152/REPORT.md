# C-PC1X-152 — Sorgenti e controller interni

Self-review. I selettori 1, 2 e 4 puntano alle stesse celle scritte dai rispettivi rami del dispatcher controller. I selettori 3 e 9, 12–31 corrispondono alla destinazione del ramo indicizzato generico. L'istruzione usa un indice word moltiplicato per due. La tabella di inizializzazione della voce usa la struttura del canale, quella di aggiornamento usa la copia nella voce. I percorsi di inizializzazione verificati in C-PC1X-140 collegano le due strutture per i codici 10–13.

Nel corpus di 416 layer, le sorgenti pitch, DSP1 e amplificatore usano il codice 1 in 190 posizioni, il 2 in 4, il 9 in 21, il 13 in 67 e il 29 in 39. Il conteggio è di posizioni, anche quando il blocco DSP non usa il modulo f2plp. La scrittura del controller dipende dal ramo effettivo, dallo stato della voce e dai valori iniziali. La corrispondenza fra numero di controller e cella non dimostra l'attivazione sonora, il valore a runtime o la provenienza da una manopola fisica. I rami speciali 5–8 e 10–11 richiedono analisi specifica.

## Replica locale

```python
from pathlib import Path
import os,hashlib
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
data=(root/'PC1X-153/firmware.bin').read_bytes()
old=(root/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(old).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert data[173254:177350]==old[173254:177350]
assert data[211822:212032]==old[211920:212130]
assert data[212118:212138]==old[212216:212236]
assert data[211822:211866].hex()=='302f001c54400c4000816200011c207c0000008372375288b03b88fe53c9fff866000106323b1a064efb1002'
assert data[212118:212138].hex()=='0c6f0020001c6c0c302f001c3987026260000684'
thresholds=data[211978:212034]
def branch(code):
 for i,threshold in enumerate(thresholds):
  if code+2<=threshold:
   if code+2!=threshold:return 212118
   pos=211866+2*(55-i)
   return 211866+int.from_bytes(data[pos:pos+2],'big',signed=True)
 return 212118
direct={1:(212326,0x64),2:(212376,0x66),4:(212386,0x6a)}
generic={3,9,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31}
for code in list(direct)+sorted(generic):
 pos=173254+8*code
 assert data[pos:pos+4].hex()=='204c41e8'
 assert int.from_bytes(data[pos+4:pos+6],'big')==0x62+2*code
 assert data[pos+6:pos+8].hex()=='4e75'
 assert data[pos+2048:pos+2056].hex()=='206e00084efaf7fc'
 if code in direct:
  where,off=direct[code]
  assert branch(code)==where
  assert data[where:where+4]==bytes([0x39,0x47,0,off])
  assert data[where:where+4]==old[where+98:where+102]
 else:assert branch(code)==212118
assert branch(6)==212540 and branch(7)==212692
assert 3+0x62!=0x62+2*3 and 13+0x62!=0x62+2*13
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
counts=Counter()
for program in reader.programs:
 for layer in program:
  for tag,positions in [(64,(22,24,27)),(80,(6,8,11)),(82,(6,8,11))]:
   for i in positions:counts[layer[tag][i]]+=1
print({i:counts[i] for i in [1,2,3,4,9,13,29]})
assert counts[13]>0

```

Gate documentale 3/3 PASS su 4fa3f46a6227c69692246a5fe156d3ee1a9c1f75. Suite completa e Android NOT RUN.
