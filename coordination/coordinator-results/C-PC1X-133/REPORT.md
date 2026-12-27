# C-PC1X-133 — Inviluppi Primary dal compilatore al calcolo dei segmenti

Self-review. Il compilatore legge 0x20 +2. Nei due percorsi osservati il bit 0 imposta il bit 0 di A4+0x1a. Nel ramo a 539438 il valore 1 salta i 16 byte dell’inviluppo. Con valore 0 i 16 byte passano alla struttura di lavoro, da +0x2a. Nel corpus 138 layer selezionano 0 e 278 selezionano 1. La corrispondenza con Natural sul pannello richiede un riscontro dedicato. Il conteggio è una previsione statica per questo ramo.

Il compilatore 0x21 conserva i sette tempi. Per tempo zero a +5, +7 o +13 copia il livello precedente già compilato. Per zero a +11 impone 100. Nei 138 layer del ramo che copia i segmenti, i quattro casi cambiano rispettivamente 10, 29, 26 e 19 livelli. Un controllo con tempo 1 in una copia locale conserva invece il livello sorgente. Il campo +14 vale zero in tutto il corpus. L’ultimo ramo lo legge come indice di livello.

Nel calcolo dei segmenti il livello indicizza la tabella 0x284bc. Il primo segmento parte dal valore di indice 0, il quinto dal valore di indice 100. I sette tempi entrano in D0. Il codice zero devia prima del calcolo, gli altri raggiungono il percorso comune. La tabella 0x282bc restituisce valori positivi per 5…255. Per 1…4 restituisce zero e il codice passa a una seconda lettura indicizzata a 542292. Questo caso interessa 38 dei 502 tempi diversi da zero nel gruppo di 138 layer. Le 464 altre letture producono word fra 1200 e 13861. Il calcolo successivo dipende anche dalla differenza fra livelli, dal percorso di modulazione e dai limiti. Nessuna conversione in secondi, misura audio o esecuzione firmware.

## Replica locale

```python
from pathlib import Path
import hashlib, os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region, walk_program_tags
from tools.pc1x_discovery.preset_alignment import primary_records
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance

root = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
loader = verify_provenance((root/"PC1X-064/object-provenance-final.json").read_bytes())["details"]["native_loader"]
sizes = {int(k):v for k,v in loader["initialized_tag_sizes"].items()}
writes = {v[0]:v[-1] for m in loader["native_registrations"] for v in m["writes"] if v[0] in (24,25,26,27)}
from collections import Counter, defaultdict
data=(root/'PC1X-153/firmware.bin').read_bytes()
old=(root/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
def getlayers(data):
    for name,rec in primary_records(data).items():
        tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
        assert end is not None
        row=None
        for p,t in tags:
            if t==9:
                row={}
                yield name,row
            if row is not None:row[t]=rec[p:p+sizes[t]]
layers=list(getlayers(data))
assert len(layers)==416 and layers==list(getlayers(old))

for a,b in [(537482,537774),(537948,538264),(538398,538586),(539308,539492),
            (542194,542486),(542804,543996)]:
    assert data[a:b]==old[a+446:b+446]
for a in [98236,99004,99516]:
    assert data[a-256:a+512]==old[a-256:a+512]

def word(offset):
    return int.from_bytes(data[offset:offset+2],"big",signed=True)

def compile_env(raw):
    assert raw[0]==33 and len(raw)==16
    values=list(raw)
    values[1]=word(539392+(raw[1]&7))&255
    for i in [5,7,11,13]:
        if raw[i]==0:
            values[i-1]=100 if i==11 else values[i-3]
    return values

assert data[539308:539392].hex()=="41fa006a24c8101b120002400007303b024414c0e6090201003f14c134db14db14db6606156afffcfffe14db14db6606156afffcfffe34db14db14db6606157c0064fffe14db14db6606156afffcfffe34db4e75"
assert data[537968:537988]==data[538404:538424]
assert data[539438:539446].hex()=="082c0000001a6612"
assert data[539464:539472].hex()=="47eb001045ea003a"
assert data[542914:542922].hex()=="43fb01f0000284bc"
assert data[542216:542224].hex()=="323b03b0000282bc"
assert data[542804:542822].hex()=="102b0028542b00284880d07b00064efb0002"
assert [542822+word(i) for i in range(542824,542840,2)]==[542912,542974,543050,543120,543202,543742,543806,543876]
for i,p in enumerate([542962,543040,543112,543196,543804,543876,543940]):
    assert data[p:p+4]==bytes([16,43,0,45+2*i])
    assert data[p+4:p+6]==bytes.fromhex("6700")
    assert data[p+8:p+12]==bytes([69,236,1,[130,130,130,140,150,150,150][i]])
    assert data[p+12:p+14]==bytes.fromhex("6000")
    assert p+14+word(p+14)==542396
for i,p in enumerate([542928,543006,543078,543162,543770,543842]):
    assert data[p:p+4]==bytes([20,43,0,44+2*i])
    assert data[p+4:p+8].hex()=="34312200"
assert data[543902:543916].hex()=='122b00363231120048c1341148c2'
assert data[542216:542224]==old[542662:542670]
assert data[542220:542224]==(0x282bc).to_bytes(4,"big")
assert word(99516+200)==0
assert word(99516)==-20000
assert word(99004+10)==1200
assert word(99004+510)==13861
assert word(98236)==0
assert data[542224:542230].hex()=='6e04323b0240'
assert data[542292:542302]==old[542738:542748]
assert [word(99004+2*i) for i in range(5)]==[0]*5
assert data[537482:537500].hex()=='41fa01d024c8528b4240101b34c043fb01f0'
assert data[537500:537504].hex()=='00027fbc'
assert data[537968:537988].hex()=='08ac0000001a301b08000000670608ec0000001a'
assert data[542396:542398].hex()=='9481'
counts=Counter()
times=Counter()
levels=Counter()
for name,v in layers:
    assert v[32][1]==v[33][1]==0
    mode=v[32][2]
    assert mode in [0,1]
    counts[mode]+=1
    raw=v[33]
    env=compile_env(raw)
    for i in [5,7,11,13]:
        if raw[i-1]!=env[i-1]:
            counts[mode,i]+=1
    for i in range(2,16,2):
        if mode==0 and 1<=env[i+1]<=4:
            counts['fallback']+=1
        levels[mode,word(99516+2*env[i])]+=1
        if env[i+1]:
            times[mode,word(99004+2*env[i+1])]+=1
    assert env[14]==0
    assert all(env[i]==raw[i] for i in [2,3,5,7,8,9,11,13,14,15])
    assert all(env[i-1]==raw[i-1] for i in [5,7,11,13] if raw[i])
    for i in [5,7,11,13]:
        control=bytearray(raw)
        control[i]=1
        assert compile_env(control)[i-1]==raw[i-1]
assert counts[0]==138 and counts[1]==278 and counts['fallback']==38
assert [counts[0,i] for i in (5,7,11,13)]==[10,29,26,19]
print(counts)
for mode in [0,1]:
    print(mode,[(len(d),sum(d.values()),min(d),max(d)) for d in [Counter({k:v for (m,k),v in counter.items() if m==mode}) for counter in (times,levels)]])
print("control",Counter((v[32][2],v[33][3]) for _,v in layers).most_common(5))
```

Gate documentale 3/3 PASS su 0241d7347adef3b654e63fc7b8ecadabb60f9230. Suite completa e Android NOT RUN. Log locale pc1x-checks-2s88uq2d.
