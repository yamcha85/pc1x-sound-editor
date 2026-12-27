# PC1X-202 — Sorgenti comuni nel lettore Primary

Il lettore OS 1.01 espone i due codici del Program e le quattro word delle sorgenti 10–13 in assenza di sostituzione esterna. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1` restituisce 51 e 61, con word −800, −1705, −1128, −1310. Il risultato è statico. I nomi sul pannello restano aperti.

Verificati 128 Program, 416 layer, gli estremi e la parità dei valori precedenti. Gate completo su 1fb14e3, 12/12, 597 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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

from tools.pc1x_discovery.preset_alignment import primary_records
from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance
loader=verify_provenance((root/"PC1X-064/object-provenance-final.json").read_bytes())["details"]["native_loader"]
sizes={int(k):v for k,v in loader["initialized_tag_sizes"].items()}
assert sizes[65]==32
def programs(f):
 result=[]
 for name,rec in primary_records(f).items():
    tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
    assert end is not None
    result.append([rec[p:p+sizes[t]] for p,t in tags if t==65])
 return result
programs1=programs(data)

assert programs1==programs(old)
assert len(programs1)==128 and all(len(v)==1 for v in programs1)
assert data[158910:158918].hex()=="41fa4eda2b48fe2c"
assert 158912+0x4eda==179098
assert data[520706:520734].hex()=="206dfe2c0c130041670e2f0b47fa008c528b4e90265f6004528b4e90"
assert data[520706:520734]==old[521152:521180]
assert data[179098:179248]==old[179098:179248]
assert data[179098:179248].hex()=="528b102c002041fa009e2b480112301b1b400116206d02d0116d0116001a548b4240101b0c2d000002ec670ab02d5e9e6704102d5e9e19400106e348397b013000000b70010c4440397b013000000c62010a4240101b19400108548b101b0c2d000002ec670ab02d5e9f6704102d5e9f19400107e348397b013000000b3601104440397b013000000c28010e101b1940010947eb0014"
assert data[522114:522138].hex()=="29690102006a2969010600722969010a00762969010e007a"
assert data[522114:522138]==old[522560:522584]
assert data[522562:522580]==data[522120:522138]
assert data[522562:522580]==old[523008:523026]
for i in range(10,14):
    a=173254+8*i
    b=175302+8*i
    assert data[a:a+8]==old[a:a+8]==bytes([32,76,65,232,0,0x62+2*i,78,117])
    assert data[b:b+8]==old[b:b+8]==bytes.fromhex("206e00084efaf7fc")
    assert b+6-2052==a+2
assert data[181556:181572].hex()=="302f0004e348303b01300000020c4e75"
assert data[182088:182344]==old[182088:182344]
assert 179160+0xb70==179172+0xc62-254==179218+0xb36==179230+0xc28-254==181564+0x20c==182088
def word(i):
    return int.from_bytes(data[182088+2*i:182090+2*i],"big",signed=True)
def source_values(rec):
    a,b=rec[6],rec[10]
    assert max(a,b)<=127
    return [word(127-a),word(a),word(127-b),word(b)]
assert [len({v[0][i] for v in programs1}) for i in [6,10]]==[47,42]
assert all(word(i)<=word(i+1) for i in range(127))
assert word(0)==word(1)==-32768
assert word(126)==word(127)==-1
assert len(blocks)==416
print(source_values(programs1[80][0]))
print(Counter(v[i] for v in blocks for i in (6,8,11) if 10<=v[i]<=13))
print([(i,word(i)) for i in [0,1,2,61,66,127]])

for f,p in [(data,227192),(old,227290)]:
    assert f[p:p+28]==data[227192:227220]
    assert f[p+34:p+52]==data[227226:227244]
    assert f[p+58:p+68]==data[227250:227260]
    for off in [28,52]:
        assert f[p+off:p+off+2]==bytes.fromhex("61ff")
        assert p+off+2+int.from_bytes(f[p+off+2:p+off+6],"big",signed=True)==181556
assert source_values(programs1[80][0])==[-800,-1705,-1128,-1310]
assert Counter(v[i] for v in blocks for i in (6,8,11) if 10<=v[i]<=13)=={13:27,12:8}
for i in range(128):
    assert source_values(bytes(10)+bytes([i]))[2:]==[word(127-i),word(i)]
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","bc802b7:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        sources=output.pop("program_sources")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        control=programs1[p-1][0]
        assert sources["control_codes"]==[control[6],control[10]]
        assert sources["words_without_external_override"]==dict(zip(map(str,range(10,14)),source_values(control)))
print(reader.decode(81,1)["program_sources"])
```
