# PC1X-205 — Controlli Timbre nel lettore Primary

Il lettore OS 1.01 espone i sette codici e le word condizionali di inizializzazione. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1` restituisce 127 e 32767 per il controller 6. Gli altri sei campi valgono zero. Il risultato rappresenta l’inizializzazione prevista, soggetta alle guardie del firmware.

Verificati 128 Program, 416 layer, le soglie e la parità degli altri valori. Gate completo su 561b9b5, 12/12, 600 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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
assert sizes[8]==16
def programs(f):
 result=[]
 for name,rec in primary_records(f).items():
    tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
    assert end is not None
    result.append([rec[p:p+sizes[t]] for p,t in tags if t==8])
 return result
programs1=programs(data)

assert programs1==programs(old)
assert len(programs1)==128 and all(len(v)==1 for v in programs1)
assert data[520066:520098]==old[520512:520544]
assert data[520066:520098].hex()=="101b0c0000016d120c0000056e0c286e0008101bb02c00266306206dfd284ed0"
assert data[520098:520230]==old[520544:520676]
assert data[520230:520306].hex()=="101b6d080a00007f1940006c101b1940004448803f003f3c007b4eb900038f82588f2f004eb9000416e4588f2940004e195b002e4a2c002c660001204240102d02ec4a0067064ef90008f180"
for f,offset,scale,dispatch in [(data,0,215624,211612),(old,446,215722,211710)]:
    for i,code in enumerate([6,13,9,12,29,1,2]):
        pos=520306+offset+38*i
        part=f[pos:pos+38]
        assert part[:10].hex()=="4240101b4a006d1e3f00"
        assert part[10:12]==part[30:32]==bytes.fromhex("4eb9")
        assert int.from_bytes(part[12:16],"big")==65536+scale
        assert int.from_bytes(part[32:36],"big")==65536+dispatch
        assert part[16:30]==bytes.fromhex("3f003f3c00")+bytes([code])+bytes.fromhex("102c002048803f00")
        assert part[36:38].hex()=="508f"
    assert f[scale:scale+24]==data[215624:215648]
    assert f[scale+24:scale+280]==data[215648:215904]
    assert f[dispatch+6:dispatch+34]==data[211618:211646]
    assert dispatch+36+int.from_bytes(f[dispatch+36:dispatch+38],"big",signed=True)==dispatch+180
assert data[402132:402152].hex()=="4a6d5ef066064a6d5ea267047001600242404e75"
def converted(x):
    return int.from_bytes(data[215648+2*x:215650+2*x],"big")
print([converted(i) for i in [0,1,22,126,127]])
print([list(v[0][9:16]) for v in programs1[80:81]])
print([sum(v[0][i]>=128 for v in programs1) for i in range(9,16)])
print([len(set(v[0][i] for v in programs1)) for i in range(7,14)])
assert data[520048:520056].hex()=="41fa00102b48fd48"
assert 520050+16==520066
assert data[520104:520106]==bytes.fromhex("121b")
assert data[520210:520212]==data[520230:520232]==data[520242:520244]==bytes.fromhex("101b")
assert data[520278:520282]==bytes.fromhex("195b002e")
assert data[520572:520588].hex()=="524b6002504b0c2b0001fff16700013a"
assert data[402132:402152]==old[402538:402558]
assert programs1[80][0][9:16]==bytes([127,0,0,0,0,0,0])
assert all(v[0][1]==5 for v in programs1)
assert all(v[0][2]<=5 for v in programs1)
assert [converted(i) for i in [0,1,22,126,127]]==[0,256,5632,32509,32767]
print([sum(v[0][i]!=0 for v in programs1) for i in range(9,16)])
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","4626ddb:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
baseline.program_controls=[v[65] for v in baseline.program_controls]
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        controls=output.pop("timbre_controls")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        for pos,code in enumerate([6,13,9,12,29,1,2],9):
            raw=programs1[p-1][0][pos]
            assert controls[str(code)]==dict(code=raw,word_if_initialized=converted(raw))
print(reader.decode(81,1)["timbre_controls"])
```
