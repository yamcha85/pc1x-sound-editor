# C-PC1X-119 — Rate LFO1 OS 1.01

Self-review. I byte +3 e +4 del tag 0x14 alimentano due lookup word nella stessa tabella, identica fra OS 1.01 e 2.02. Il compilatore produce la prima word e la differenza seconda meno prima, incrementata di uno soltanto sul ramo positivo. Il controllo invertito fallisce per tutte le coppie con valori diversi. L’estensione sperimentale di 256 posizioni contiene 187 valori distinti, strettamente crescenti fino all’indice 186 e costanti da lì. Questo non stabilisce un limite di pannello.

Tra i 400 layer con tag sono presenti 100 coppie distinte, con codici fra 0 e 184. In 275 casi il primo supera il secondo, in sette sono uguali. Le etichette Min/Max non giustificano una regola di ordinamento obbligatoria nell’editor. Oltre all’handler, un secondo riferimento alla base è in una sequenza di indirizzi contigui, senza conversione Hz dimostrata. Il controllo +1 non ha match. La prova PC2 non determina le unità in PC1X. Nessuna esecuzione o nuova prova hardware.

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
    h=524392+shift
    def u(i,w=2):return int.from_bytes(data[i:i+w],'big')
    def ins(i):return image.decode(65536+i)
    def refs(x):return [m.start() for m in re.finditer(re.escape(x.to_bytes(4,'big')),data) if m.start()%2==0]
    table=u(h+22,4)-65536
    assert table==97468
    assert ins(h+18).mnemonic=='lea.l' and u(h+20)==0x01f0
    assert ins(h+30).op_str=='(a1, d0.w * 2), d0'
    assert ins(h+38).op_str=='(a1, d1.w * 2), d1'
    assert ins(h+42).op_str=='d0, d1' and ins(h+44).mnemonic=='ble.b'
    assert ins(h+46).op_str=='#$1, d1'
    assert ins(h+48).op_str=='d1, (a2)+' and ins(h+50).op_str=='d0, (a2)+'
    assert refs(table+65536)==[188640,h+22] and not refs(table+65537)
    assert all(u(i,4)>>16==2 for i in range(188632,188713,4))
    assert data[table:table+512]!=data[table+1:table+513]
    from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags
    rates=[]
    for rec in primary_records(data).values():
        tags,_=walk_program_tags(rec,4+int.from_bytes(rec[4:6],'big'),sizes)
        rates.extend((rec[i+3],rec[i+4]) for i,t in tags if t==20)
    assert len(rates)==400 and len(set(rates))==100
    assert max(max(pair) for pair in rates)==184
    def read(code):
        pos=table+2*code
        return int.from_bytes(data[pos:pos+2],'big',signed=True)
    words=[read(i) for i in range(256)]
    assert all(a<b for a,b in zip(words[:186],words[1:187]))
    assert len(set(words[186:]))==1
    assert sum(x>y for x,y in rates)==275
    def compiled(x,y):
        diff=read(y)-read(x)
        return read(x),diff+int(diff>0)
    assert all(compiled(x,y)!=compiled(y,x) for x,y in rates if x!=y)
    print(len(rates),len(set(rates)),len(set(words)),sum(x==y for x,y in rates))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
    return words,rates
import re
a=check('PC1X-153','be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630',0)
b=check('PC1X-063','36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725',-delta)
assert a==b
```

Gate documentale 3/3 PASS su 473b95570b3e10f9b55e761f523234193f720b6e. Suite completa e Android NOT RUN. Log locale pc1x-checks-g7pnvqe1.
