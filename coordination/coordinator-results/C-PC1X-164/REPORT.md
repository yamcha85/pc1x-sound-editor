# C-PC1X-164 — Costanti distinte per fase

Self-review. I selettori 96, 104, 120 e 252 restituiscono una word costante zero nella tabella usata dal wrapper di aggiornamento. Nei corrispondenti slot della tabella usata dal percorso Note On non compare la stessa forma di lettura letterale. Questo non prova che il valore Note On sia diverso da zero: la sua provenienza rimane da seguire. La separazione fra le due tabelle e i rispettivi wrapper è la stessa verificata in C-PC1X-129; per LFO e FUN si applica il collegamento al frame di C-PC1X-128.

La scansione dei 256 selettori trova inoltre 122 costanti riconosciute in entrambe le tabelle e nessuna costante riconosciuta soltanto nella tabella Note On. Le finestre coincidono nelle due immagini. Nei 416 layer, le sorgenti 96, 104, 120 e 252 compaiono rispettivamente 76, 0, 2 e 10 volte nei gruppi decodificati: 88 posizioni, non eventi indipendenti né misure runtime. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
from collections import Counter
import hashlib,os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert d[173254:177350] == o[173254:177350]
im = Image(d,65536)
def table(off):
    assert im.decode(65536+off).mnemonic == 'lea.l'
    return off+2+int.from_bytes(d[off+2:off+4],'big',signed=True)
assert (table(158664),table(158672)) == (173254,175302)
assert im.decode(65536+178184).op_str == '$f0(a5), -$10(a6)'
assert im.decode(65536+178298).op_str == '$f4(a5), -$10(a6)'
def literal(code,phase):
    pos = 173254 + phase*2048 + 8*code
    slot = d[pos:pos+8]
    return int.from_bytes(slot[6:8],'big',signed=True) if slot[:6] == bytes.fromhex('41fa00044e75') else None
u = {i:literal(i,0) for i in range(256) if literal(i,0) is not None and literal(i,1) is None}
both = {i for i in range(256) if literal(i,0) is not None and literal(i,1) is not None}
reverse = {i for i in range(256) if literal(i,0) is None and literal(i,1) is not None}
assert u == {96:0,104:0,120:0,252:0}
assert len(both) == 122 and not reverse
reader = PrimaryLayerDecoder(d,(r/'PC1X-064/object-provenance-final.json').read_bytes())
c = Counter()
for program,rows in enumerate(reader.programs,1):
    for layer,_ in enumerate(rows,1):
        x = reader.decode(program,layer)
        for group in (x['pitch'],x['amplifier'],x['dsp_candidates']['filter_modulation'],x['dsp_candidates']['shape_modulation']):
            if group:
                for key in ('source1','depth_source','source2'):
                    c[group[key]['code']] += 1
        for name in ('lfo1','lfo2'):
            if 'source_code' in x[name]:
                c[x[name]['source_code']] += 1
        for name in ('fun1','fun2','fun3','fun4'):
            c.update(x[name].get('input_codes',[]))
assert {i:c[i] for i in u} == {96:76,104:0,120:2,252:10}
print(u,{i:c[i] for i in u})
```

Gate documentale 3/3 PASS su 0afd225d09909bef4a7520f8798504e72757be9e. Suite completa e Android NOT RUN.
