# C-PC1X-167 — Inizializzazione della funzione 61

Self-review. La risorsa FUN 61, denominata `Sample B On A`, ha nel ramo iniziale verificato due letture di word: prima A, poi B. Confronta A come signed con 16384. Se A è minore, la metà alta della long scritta è zero; se A è maggiore o uguale, la metà alta contiene la word B. Il ramo non basso cambia anche la continuazione. La metà bassa della long e gli effetti successivi non sono stabiliti. Questa è la regola statica della risorsa, non una dimostrazione dei valori o dell'attivazione di una determinata istanza a runtime.

La risorsa è identica nelle due immagini. Nei 416 layer factory sono presenti 78 blocchi FUN 61; 76 usano il selettore 96 come A, con B=67 in 73 casi e B=6 in 3. Gli altri due usano A=112 e B=127. Per il selettore 96, C-PC1X-164 verifica zero nel percorso di aggiornamento e C-PC1X-166 identifica solo l'indirizzo relativo in Note On: il valore iniziale di A rimane ignoto. La verifica della soglia copre tutte le 65.536 word signed e include il controllo con ingressi scambiati. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
from collections import Counter
import hashlib,os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
_,a = scan_region(Image(d,0),514938,69130)
_,b = scan_region(Image(o,0),515384,69130)
x, = [z for z in a if z.family == 115 and z.ident == 61]
y, = [z for z in b if z.family == 115 and z.ident == 61]
assert x.size == y.size == 168
assert d[x.address:x.address+x.size] == o[y.address:y.address+y.size]
p = x.address+4+int.from_bytes(d[x.address+4:x.address+6],'big')
assert p == 532984
assert p+int.from_bytes(d[p:p+2],'big') == 532994
assert d[p+10:p+62].hex() == '41fa005824c8226efff0305b4eb1800024c83210305b4eb1800024c830100c4140006c044280600a41fa00422548fff4484024c0'
im = Image(d,65536)
for pos,mnemonic,operand in [(533012,'move.w','(a0), d1'),(533022,'move.w','(a0), d0'),
                             (533024,'cmpi.w','#$4000, d1'),(533028,'bge.b','$9222a'),
                             (533030,'clr.l','d0'),(533042,'swap','d0'),
                             (533044,'move.l','d0, (a2)+')]:
    ins = im.decode(65536+pos)
    assert (ins.mnemonic,ins.op_str) == (mnemonic,operand)
for value in range(65536):
    result = (value-0x4000)&0xffff
    n = bool(result&0x8000)
    v = bool((value^0x4000)&(value^result)&0x8000)
    signed = value if value < 0x8000 else value-65536
    assert (n == v) == (signed >= 16384)
def high(a,b):
    return b & 0xffff if a >= 16384 else 0
assert high(16383,16384) == 0 and high(16384,16383) == 16383
assert high(-32768,-1) == 0 and high(32767,-1) == 65535
reader = PrimaryLayerDecoder(d,(r/'PC1X-064/object-provenance-final.json').read_bytes())
c = Counter()
for program,rows in enumerate(reader.programs,1):
    for layer,_ in enumerate(rows,1):
        data = reader.decode(program,layer)
        for name in ('fun1','fun2','fun3','fun4'):
            item = data[name]
            if item.get('function_code') == 61:
                c[tuple(item['input_codes'])] += 1
assert dict(c) == {(96,67):73,(96,6):3,(112,127):2}
print('threshold words',65536,'FUN 61 blocks',sum(c.values()))
```

Gate documentale 3/3 PASS su e705b8d2167a1e759218833319a7fc31fa98fb76. Suite completa e Android NOT RUN.
