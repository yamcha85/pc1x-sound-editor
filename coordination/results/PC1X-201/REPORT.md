# PC1X-201 — Amplificazione nel lettore Primary

Il lettore OS 1.01 espone la base, due word di tracking, tre selettori, le profondità e la differenza compilata. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1` restituisce base 1200, tracking 0 e 1000, sorgente 13 e profondità −1000. Il nome della sorgente e la scala in dB restano aperti.

Verificate nove word per ciascuno dei 416 layer, 47 basi distinte, 149 casi negativi e la parità dei valori precedenti. Gate completo su bc802b7, 12/12, 596 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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
audit=(root/"PC1X-152/audit-final.json").read_bytes()
assert hashlib.sha256(audit).hexdigest()=="b8e6f00302db5e7d986e2dae531786de85143cd46aa756a6e7d1bd01976fe1c1"
found=False
for item in json.loads(audit)["comparisons"]:
 if [v["offset"] for v in item.get("body_changes",[])]==[506]:
  assert item["program"]=="Solar Lead" and item["status"]=="restore_exact"
  assert item["hashes"][0]==item["hashes"][2]
  assert [(v["before"],v["after"]) for v in item["body_changes"]]==[(6,5)]
  found=True
assert found
assert data[562154:565716]==old[562600:566162]
assert data[562154:562190].hex()=="41fa00162b48fb2c0c6d002400f86c063b7c002400f84e75206e00084a28002c671a6008"
assert data[562214:562308].hex()=="41fa00d424c8101b4880c1fc00c834c0528b101b4880d040d04034c0101b4880c1fc00c834c04240101be74834c0101b4880c1fc00c834c04240101be74834c0101b4880c1fc00c8121b4881c3fc00c8924034c134c04240101be74834c0"
assert data[562434:562464]==data[563634:563664]
assert data[562434:562464].hex()=="305b302c00a4c1dbe080d1c0302c00aac1dbd080484090c0d0ec004e24c8"
assert data[562198:562206].hex()=="41fa071c24c8600e"
assert data[562214:562218].hex()=="41fa00d4"
assert 562198+2+0x71c==564020
assert 562214+2+0xd4==562428
assert all(b[:2]==bytes([82,1]) for b in blocks)
def compile_amp(b):
    def signed(i):
        return int.from_bytes(b[i:i+1],"big",signed=True)
    return (200*signed(2),4*signed(4),200*signed(5),8*b[6],200*signed(7),
            8*b[8],200*(signed(10)-signed(9)),200*signed(9),8*b[11])
values=[compile_amp(b) for b in blocks]
assert len(values)==416
b=bytearray(reader.programs[80][0][82])
assert b[2]==6
origin=compile_amp(b)
b[2]=5
assert compile_amp(b)==(1000,)+origin[1:]
b[2]=6
b[3]^=1
assert compile_amp(b)==origin
b[4]^=1
assert compile_amp(b)[1]==origin[1]+4 and compile_amp(b)[0]==origin[0]
print(origin,len(set(v[0] for v in values)),sum(v[0]<0 for v in values))
print([(min(v),max(v)) for v in zip(*values)])
print(sum(abs(v[6])>32767 for v in values))

assert data[564026:564056]==data[562434:562464]
assert len(set(v[0] for v in values))==47
assert sum(v[0]<0 for v in values)==149
assert all(abs(v[6])<=32767 for v in values)
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","4395c32:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        amp=output.pop("amplifier")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        assert amp["unit"] is None
        assert (amp["base_word"],*amp["tracking_words"],amp["source1"]["compiled_selector"],
                amp["source1_depth_word"],amp["depth_source"]["compiled_selector"],
                amp["depth_difference_word"],amp["depth_words"][0],
                amp["source2"]["compiled_selector"])==compile_amp(tags[82])
        assert amp["depth_words"][1]==amp["depth_words"][0]+amp["depth_difference_word"]
print(reader.decode(81,1)["amplifier"])
```
