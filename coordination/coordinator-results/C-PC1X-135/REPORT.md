# C-PC1X-135 — Selettore DSP e conversione del filtro

Self-review. La registrazione iniziale a 158806 installa il gestore che salta 15 byte. Il modulo nativo hob, record 553166, assegna successivamente tre voci della tabella dei tag allo stesso indirizzo 553238. Questo spiega il limite di C-PC1X-126. Il percorso statico nel compilatore del layer a 521674 avanza sul tag 0x50 e chiama la prima voce. Il gestore legge il byte +1. Per un selettore positivo usa una tabella di puntatori a partire da A5−0x4d8, con passo quattro. Per ID 2 la voce A5−0x4d0 è registrata da f2plp, record 569790, e punta a 569858. La sequenza e il corpo della funzione coincidono nelle due immagini. Il riscontro riguarda il percorso successivo alle registrazioni. L’avvio effettivo OS 1.01 resta fuori dalla prova.

A 569864 la funzione legge +2 e +3 con estensione del segno e scrive la word 100 × signed(+2) + signed(+3). Il byte +4 produce una word distinta pari a 2 × signed(+4). Il callback a 570100 legge la prima word, combina i contributi di modulazione e applica due limiti superiori diversi e lo stesso limite inferiore. Le due letture successive usano le basi 0x1e98e e 0x10588. La conversione è dimostrata fino alla word interna. Il valore finale dipende dallo stato della voce.

In tutti i 99 layer con selettore 2 l’algoritmo è 1. Sono osservate 51 word fra −4800 e 7900. Il controllo unsigned diverge in 35 casi. Tre layer presentano +3 diverso da zero. Per il primo layer del Program 81, con +3 a zero, le due variazioni isolate del byte 474 documentate in PC1X-152/155 producono rispettivamente −1200 → −1100 e −1200 → 0. La variazione di controllo a +3 produce −1199, quella a +4 conserva −1200. Il confronto usa gli aggregati delle catture con restore esatto e il contesto della versione factory. Nessun replay di avvio, nessuna attribuzione in Hz, nessuna autorizzazione di modifica.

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

import json
from tools.pc1x_discovery.cpu32_trace import Image
audit=(root/"PC1X-152/audit-final.json").read_bytes()
assert hashlib.sha256(audit).hexdigest()=="b8e6f00302db5e7d986e2dae531786de85143cd46aa756a6e7d1bd01976fe1c1"
changes=[]
anchors=[]
for item in json.loads(audit)["comparisons"]:
    if [v["offset"] for v in item.get("body_changes",[])]==[474]:
        assert item["program"]=="Solar Lead" and item["status"]=="restore_exact"
        assert item["hashes"][0]==item["hashes"][2]
        anchors.append(item["hashes"][0])
        delta=item["body_changes"][0]
        changes.append((delta["before"],delta["after"]))
assert changes==[(244,245),(244,0)] and len(set(anchors))==1

def signed(byte):
    return byte-256 if byte>=128 else byte

def verify(image,shift):
    def raw(p,q):
        return image[p+shift:q+shift]
    def target(p):
        assert raw(p,p+2)==bytes.fromhex("41fa")
        return p+2+int.from_bytes(raw(p+2,p+4),"big",signed=True)
    _,records=scan_region(Image(image,0),514938+shift,69130)
    native=[r for r in records if r.family==98]
    assert len(native)==28
    entries=[r.address+4+int.from_bytes(image[r.address+4:r.address+6],"big")-shift for r in native]
    assert entries==[m["entry"]-65536-446 for m in loader["native_registrations"]]
    assert entries.index(553176)<entries.index(569802)
    assert raw(553166,553176).endswith(b"hob\0") and raw(569790,569802).endswith(b"f2plp\0")
    assert image[158806:158824].hex()=="41fa4b6443edfe68303c000f22c851c8fffc"
    assert image[178108:178114].hex()=="47eb000f4e75"
    assert raw(553176,553230).hex()=="41fa003c43edfe68303c000222c851c8fffc41fa00ee2b48fb2441fa01022b48fb2041fa002a43edfb28303c007f22c851c8fffc4e75"
    assert target(553176)==553238 and target(553210)==553254
    assert raw(553238,553254).hex()=="101b6f0c488020750530fffffb284ed0"
    assert raw(569802,569818).hex()=="41fa00362b48fb3041fa001e2b48fb3c"
    assert 0xfb28+4*2==0xfb30 and target(569802)==569858
    assert target(569810)==569842
    assert raw(569842,569850).hex()=="41fa064e24c8600e"
    assert raw(521674,521686).hex()=="0c1b0050660e206dfe684e90"
    assert raw(521696,521708).hex()=="0c1b0051660e206dfe6c4e90"
    assert raw(521724,521736).hex()=="0c1b0052660e206dfe704e90"
    assert raw(548782,548788).hex()=="47eb00104e75"
    assert raw(569858,569888).hex()=="41fa00f024c8101b4880c1fc0064121b4881d04134c0101b4880d04034c0"
    assert target(569858)==570100
    assert raw(570100,570140).hex()=="4a2effd26600042841fa02fa24c8305b302c00a4c1dbe080d1c0302c00a6c1dbd0804840d0c024c8"
    assert raw(570174,570216).hex()=="45eaffea225a205a3010c1dad0804840d2c0205a3010c1dad0804840d05a205ac1d0d0804840d2c02409"
    assert raw(570216,570256).hex()=="b2fc1cca6f06327c1cca600ab2fcf3bf6c04327cf3bfd2fc10513209e549f83919400001e98e34c1"
    assert raw(570256,570272).hex()=="2242b2fc1ea66f06327c1ea6600ab2fc"
    assert raw(570272,570296).hex()=="f3bf6c04327cf3bfd2fc10513209e549f839194000010588"
    assert raw(570088,570092).hex()=="548b4e75"
    return raw(569802,572480)

assert verify(data,0)==verify(old,446)
def compiled(block):
    assert block[0]==80 and block[1]==2
    return 100*signed(block[2])+signed(block[3]),2*signed(block[4])
selected=[v[80] for _,v in layers if v[80][1]==2]
assert len(selected)==99
assert all(v[64][30]==1 and v[82][1]==1 for _,v in layers if v[80][1]==2)
assert all(list(v)[-4:]==[64,80,81,82] for _,v in layers)
solar=[v[80] for n,v in layers if n==b"Solar Lead"]
assert len(solar)==4 and all(block[1]==2 for block in solar)
assert solar[0][2]==244 and solar[0][3]==0
assert all(solar[0][2]==before for before,_ in changes)
def altered(pos,value):
    block=bytearray(solar[0])
    block[pos]=value
    return compiled(block)
assert compiled(solar[0])==(-1200,0)
assert [altered(2,v) for _,v in changes]==[(-1100,0),(0,0)]
assert altered(3,1)==(-1199,0) and altered(4,1)==(-1200,2)
assert len([b for b in selected if b[3]!=0])==3
assert sum(signed(b[2])!=b[2] for b in selected)==35
assert len({compiled(b)[0] for b in selected})==51
assert min(compiled(b)[0] for b in selected)==-4800 and max(compiled(b)[0] for b in selected)==7900
assert (root/"PC1X-153/firmware.bin").read_bytes()==data
assert (root/"PC1X-063/firmware.bin").read_bytes()==old
print(len(selected), Counter(compiled(b)[0] for b in selected).most_common(3),sum(b[2]>=128 for b in selected))
print([compiled(b) for b in solar])
```

Gate documentale 3/3 PASS su 670a6b06a87b11a475c768243d232ad6df359aca. Suite completa e Android NOT RUN. Log locale pc1x-checks-yp8nt6el.
