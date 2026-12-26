# C-PC1X-121 — Secondo LFO

Self-review. Le registrazioni native dei tag 0x14 e 0x15 risolvono due ingressi distinti, con identico scarto fra immagini. Il secondo testa un byte di stato. Quando è zero, il salto raggiunge direttamente il primo handler, condividendo lettura della velocità, due lookup, fase e selezione della forma. Quando è diverso da zero, il ramo scrive una costante e avanza di sette byte senza leggere i cinque valori. Lo stato effettivo non è dimostrato.

Rettifica rispetto a C-PC1X-089. I 133 casi coincidono con i soli tag adiacenti. La scansione completa dei 416 layer rileva 208 tag 0x15, dei quali 204 nello stesso layer di 0x14. Altri 71 stanno nello stesso layer senza adiacenza e 4 non hanno il primo tag. Le due versioni concordano. Tutti i 208 codici forma risolvono la famiglia 114, con 15 forme osservate. Entrambi i codici di velocità sono entro 0…186. La fase è zero nei 133 casi adiacenti, mentre nel corpus completo ricorrono 0, 1 e 2. La corrispondenza va applicata al tag effettivamente presente, senza dedurre la presenza dall’adiacenza. Nessuna prova fisica o esecuzione firmware.

## Replica locale

```python
from pathlib import Path
import os,json,hashlib
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
ctx=json.loads((root/'PC1X-182/context-summary.json').read_text('utf8'))
prior=json.loads((root/'PC1X-128/replay.json').read_text('utf8'))['solar']['20/0']
ptr=next(e['value'] for e in prior['events'] if e['site']==0x90276)
anchor=json.loads((root/'PC1X-153/anchor-detail.json').read_text('utf8'))
delta=anchor['lookup']['new_site']-anchor['lookup']['old_site']
assert delta==-446
from tools.inspect_sound import compact_layers,PHASE,SHAPE
from tools.pc1x_discovery.preset_alignment import primary_records
from collections import Counter
prov=root/'PC1X-064/object-provenance-final.json'
assert hashlib.sha256(prov.read_bytes()).hexdigest()=='58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318'
sizes={int(k):v for k,v in json.loads(prov.read_text())['details']['native_loader']['initialized_tag_sizes'].items()}
replay=json.loads((root/"PC1X-128/replay.json").read_text("utf8"))["solar"]
def check(folder,pin,shift):
    path=root/folder/'firmware.bin'
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==pin
    image=Image(data,65536)
    registrations=json.loads(prov.read_text())['details']['native_loader']['native_registrations']
    writes={v[0]:v[-1] for m in registrations for v in m['writes'] if v[0] in (20,21)}
    first,second=[writes[i]-65536+delta+shift for i in (20,21)]
    assert first==524392+shift and second==524626+shift
    assert image.decode(65536+first-26).mnemonic=='lea.l'
    assert image.decode(65536+first-18).mnemonic=='lea.l'
    assert int.from_bytes(data[first-24:first-22],'big')+first-24==first
    assert int.from_bytes(data[first-16:first-14],'big')+first-16==second
    assert image.decode(65536+second).op_str=='-$c(a6)'
    assert image.decode(65536+second+4).mnemonic=='beq.w'
    assert second+6+int.from_bytes(data[second+6:second+8],'big',signed=True)==first
    assert image.decode(65536+second+14).op_str=='#$166, (a2)+'
    assert image.decode(65536+second+18).op_str=='#$7, a3'
    assert image.decode(65536+second+20).mnemonic=='rts'
    from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags
    _,records=scan_region(image,65536+524710+shift,len(data)-524710-shift,header_size=0)
    family={r.ident:r for r in records if r.family==114}
    values=[]
    isolated=[]
    seen=False
    both=0
    total=0
    for rec in primary_records(data).values():
        tags,_=walk_program_tags(rec,4+int.from_bytes(rec[4:6],'big'),sizes)
        for k,(i,t) in enumerate(tags):
            if t==9:
                seen=False
                total+=1
            if t==20:seen=True
            if t==21:
                both+=int(seen)
                if tags[k-1]!=(i-8,20):
                    isolated.append(tuple(rec[i+2:i+7]))
                    continue
                values.append(tuple(rec[i+2:i+7]))
    assert len(values)==133 and both==204 and total==416
    print('isolated',len(isolated),sum(v[-1] in family and v[1]<=186 and v[2]<=186 for v in isolated))
    assert all(v[-1] in family and v[1]<=186 and v[2]<=186 for v in values)
    print([len(set(x)) for x in zip(*values)],set(v[3] for v in values))
    assert all(v[-1] in family and v[1]<=186 and v[2]<=186 for v in isolated)
    assert len(isolated)==75 and len(set(v[4] for v in values+isolated))==15
    print('all',len(values+isolated),len(set(v[4] for v in values+isolated)),set(v[3] for v in values+isolated))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
    return values,isolated
a=check('PC1X-153','be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630',0)
b=check('PC1X-063','36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725',-delta)
assert a==b
```

Gate documentale 3/3 PASS su 86c7367d35225249e8e4602e5e8272d1029fdf59. Suite completa e Android NOT RUN. Log locale pc1x-checks-g1oq4txr.
