# C-PC1X-117 — Origine della tabella LFO1

Self-review. Nei due siti di inizializzazione PC1X-182, il caricamento di A4 precede la destinazione di 38 byte. La catena delle chiamate usa il medesimo registro senza riassegnazione locale. Il bersaglio legge la directory globale, sottrae l’ID base, verifica il limite e preleva il puntatore in una tabella con passo 4. La chiamata immediatamente prima della scrittura dello slot LFO1 richiede la famiglia 114. Le chiamate adiacenti usano 158 e 115. La corrispondenza vale per entrambe le immagini.

L’handler del tag 0x14 legge lo stesso slot. Il byte Shape passa all’indice della directory della famiglia. Per il record 20, Triangle, il puntatore e la destinazione calcolata come record +4 più la word a +4 coincidono con PC1X-128 in OS 2.02 e con la traslazione verificata in OS 1.01. Le voci 19 e 21 differiscono. La sezione contiene 45 record in entrambe le immagini. Il collegamento è statico, condizionato all’inizializzazione della directory secondo il modello. Nessuna prova del contenuto della RAM di uno strumento fisico, esecuzione o scrittura.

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
def check(version,folder,pin,shift):
    path=root/folder/'firmware.bin'
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==pin
    base=65536
    image=Image(data,base)
    def ins(off):
        return image.decode(base+off)
    def u(off,w=2):
        return int.from_bytes(data[off:off+w],'big')
    sites=[v['root_offset'] for v in ctx['contexts_local_only'][version]]
    assert len(sites)==2
    for s in sites:
        assert ins(s-38).op_str.endswith('a4')
        target=u(s-36,4)-base
        assert target==167742
        assert ins(s-2).op_str=='(a4)' and u(s-4)==114
        assert ins(s).op_str=='d0, $2e0(a5)'
        assert ins(s-12).op_str=='(a4)' and u(s-14)==158
        assert ins(s+8).op_str=='(a4)' and u(s+6)==115
        assert all(ins(s-j).op_str=='(a4)' for j in (2,12,22,32))
    assert ins(target).op_str=='$19e(a5), a0'
    assert ins(target+6).op_str=='$4(a7), d0'
    assert ins(target+18).op_str=='(a0, d0.w * 4), d0'
    h=524392+shift
    assert ins(h+62).op_str=='$2e0(a5), a0'
    assert ins(h+68).op_str=='(a3)+, d0'
    assert ins(h+72).mnemonic=='sub.w' and ins(h+74).mnemonic=='cmp.w'
    assert ins(h+80).op_str=='(a0, d0.w * 4), d0'
    assert ins(h+90).op_str=='#$4, a0'
    assert ins(h+92).op_str=='(a0), a0'
    assert ins(h+96).op_str=='(a0)'
    _,records=scan_region(image,base+524710+shift,len(data)-524710-shift,header_size=0)
    family={r.ident:r for r in records if r.family==114}
    assert len(family)==45
    def entry(i):
        p=family[i].address-base
        return p+4+u(p+4)
    p=family[20].address-base
    assert data[p+6:p+14]==b'Triangle'
    assert p+base==ptr+shift+delta
    assert entry(20)+base==prior['target']+shift+delta
    assert all(entry(i)!=entry(20) for i in (19,21))
    assert all(r.ident!=20 or r.address!=p+base for r in records if r.family in (115,158))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
    print(version,len(family),len(sites))
check('OS1.01','PC1X-153','be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630',0)
check('OS2.02','PC1X-063','36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725',-delta)
```

Gate documentale 3/3 PASS su 5be3a8847c59bb6ced7595ccca432f41562d41bc. Suite completa e Android NOT RUN. Log locale pc1x-checks-y417xl6l.
