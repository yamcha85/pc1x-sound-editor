# C-PC1X-118 — Forme e fasi LFO1 nei Primary

Self-review. Nei 128 Program e 416 layer, 400 hanno il tag LFO1, 16 ne sono privi. Tutti i 400 codici forma risolvono una risorsa della famiglia 114. Sono presenti 18 forme distinte sulle 45 disponibili nella directory, fra cui il codice 0 con etichetta None, 4 Sine e 20 Triangle. Le 45 etichette sono distinte e gli entry point ricadono nei rispettivi record. Le due versioni concordano su etichette e conteggi. Il byte fase adiacente risolve anch’esso un ID in 400/400 casi ma differisce dalla forma in 230. La disambiguazione viene dalle istruzioni del lettore, non dalla sola risoluzione di ID.

Le fasi osservate sono 0, 1, 2, 3. La maschera 3 e la rotazione word a destra di due bit producono rispettivamente 0, 16384, 32768 e 49152. Gli otto casi storici PC1X-128 per le forme 20 e 21 concordano su destinazione e word di ingresso. La prova riguarda la selezione delle risorse e la codifica della fase, senza inferenza su gradi, risposta audio o legalità di scrittura. Nessuna esecuzione o nuova prova hardware.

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
    _,records=scan_region(image,65536+524710+shift,len(data)-524710-shift,header_size=0)
    family={r.ident:r for r in records if r.family==114}
    assert len(family)==45
    def name(r):
        return image.read(r.address+6,r.size-6).split(b'\0')[0].decode('ascii')
    names={i:name(r) for i,r in family.items()}
    tags=[l for rec in primary_records(data).values() for l in compact_layers(rec,sizes)]
    assert len(tags)==416
    shapes=Counter(l.get(SHAPE) for l in tags)
    phases=Counter(l.get(PHASE) for l in tags)
    assert len(set(names.values()))==45
    assert shapes[None]==phases[None]==16
    assert set(phases)-{None}==set(range(4))
    assert len(set(shapes)-{None})==18
    assert all(i in names for i in shapes if i is not None)
    assert sum(l.get(SHAPE)!=l.get(PHASE) for l in tags)==230

    assert image.decode(65536+524446+shift).op_str=='#$3, d3'
    assert image.decode(65536+524450+shift).op_str=='#$2, d3'
    def entry(r):
        return r.address+4+int.from_bytes(image.read(r.address+4,2),'big')
    assert all(r.address<entry(r)<r.address+r.size for r in family.values())
    assert len({entry(r) for r in family.values()})==45
    assert all(image.decode(entry(r)) for r in family.values())
    for i in (20,21):
        for phase in range(4):
            row=replay[f'{i}/{phase}']
            assert entry(family[i])==row['target']+shift+delta
            assert row['input_word']==phase<<14
    print(len(names),len(shapes)-1,sum(shapes.values())-shapes[None],len(tags))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
    return names,shapes,phases
a=check('PC1X-153','be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630',0)
b=check('PC1X-063','36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725',-delta)
assert a==b
```

Gate documentale 3/3 PASS su 4ac9e2f38671d291a14294a2d21f0c71a42f91f5. Suite completa e Android NOT RUN. Log locale pc1x-checks-72z0djgl.
