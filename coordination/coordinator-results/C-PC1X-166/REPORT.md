# C-PC1X-166 — Celle Note On per sorgenti distinte per fase

Self-review. Nella tabella Note On i selettori 96, 104, 120 e 252 restituiscono rispettivamente gli indirizzi relativi `a4+0x94`, `a4+0xac`, `a4+0x8a` e `a4+0x88`. I quattro slot sono identici nelle due immagini e restituiscono un indirizzo, non una word letterale. I controlli sui selettori immediatamente vicini producono slot diversi. Le 88 posizioni già contate in C-PC1X-164 restano letture strutturali: nessun valore di quelle celle è qui dimostrato.

Il wrapper Note On carica inizialmente `a4` dall'argomento al chiamante. Il chiamante individuato seleziona il puntatore da una tabella indicizzata e lo passa al wrapper. Per attribuire un valore alla sorgente occorre ancora ancorare lo stesso oggetto al momento del callback e identificare il writer che ha popolato la cella. In particolare, la scrittura a `+0x88` osservata a 168532 usa un `a4` caricato da un'altra radice: l'uguaglianza dell'offset da sola non prova identità dell'oggetto. Non si può usare come valore reale lo zero impostato per scelta nel replay di PC1X-066. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
import hashlib,os
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for code,offset in {96:0x94,104:0xac,120:0x8a,252:0x88}.items():
    p = 175302+8*code
    assert d[p:p+8] == bytes.fromhex('41ec')+offset.to_bytes(2,'big')+bytes.fromhex('4e754e71')
    assert o[p:p+8] == d[p:p+8]
    for neighbor in (code-1,code+1):
        q = 175302+8*neighbor
        assert d[q:q+8] != d[p:p+8]
assert d[178290:178308] == o[178290:178308]
assert d[210432:210460] == o[210530:210558]
assert d[210648:210660] == o[210746:210758]
for f,site,target in [(d,210660,178290),(o,210758,178290)]:
    assert f[site:site+2] == b'\x61\xff'
    assert site+2+int.from_bytes(f[site+2:site+6],'big',signed=True) == target
assert d[168398:168466] == o[168398:168466]
assert d[168476:168548] == o[168476:168548]
print('four Note On cells; writer identity unresolved')
```

Gate documentale 3/3 PASS su bc4df5e6d553feb8404da87967aaaff67ca82aa8. Suite completa e Android NOT RUN.
