# PC1X-216 — Sorgenti LFO e FUN

Il lettore rende esplicite, per ogni sorgente LFO e per ciascuno dei due ingressi FUN, le celle controller e le word costanti già dimostrate per le tabelle condivise. Mantiene i codici originali e non attribuisce un valore corrente alle celle controller. Le condizioni di attivazione di LFO2, FUN2 e FUN4 restano invariate e non provate. Le prove sulla base condivisa sono in C-PC1X-128/129; costanti e associazioni controller in C-PC1X-144/152.

Confrontati 416 layer con la versione precedente: 533 sorgenti LFO e 2.058 ingressi FUN. Nei dettagli aggiunti compaiono 322 riferimenti a celle controller e 1.447 riferimenti a costanti; i conteggi sono posizioni, non controlli indipendenti né valori misurati sulla tastiera. Tutti gli altri campi coincidono. I blocchi assenti rimangono assenti. Test sintetici per controller, caso speciale non risolto e costanti. Nessuna prova fisica o scrittura. Self-review, non indipendente.

## Replica locale

```python
from pathlib import Path
import os,subprocess,types
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','7fea410:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
n = 0
c = Counter()
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x,y = a.decode(pi,li),b.decode(pi,li)
        n += 1
        for name in ('lfo1','lfo2'):
            item = x[name]
            if 'source_code' in item:
                info = item.pop('source_detail')
                assert info['code'] == item['source_code']
                assert info['compiled_selector'] == 8*info['code']
                c['lfo'] += 1
                c['controller'] += 'controller_cell' in info
                c['constant'] += 'constant_word' in info
            else:
                assert 'source_detail' not in item
        for name in ('fun1','fun2','fun3','fun4'):
            item = x[name]
            if 'input_codes' in item:
                details = item.pop('input_details')
                assert [v['code'] for v in details] == item['input_codes']
                c['fun_inputs'] += len(details)
                c['controller'] += sum('controller_cell' in v for v in details)
                c['constant'] += sum('constant_word' in v for v in details)
            else:
                assert 'input_details' not in item
        assert x == y
assert n == 416
assert dict(c) == {'lfo':533,'controller':322,'constant':1447,'fun_inputs':2058}
print(n,dict(c))
```

Gate completo 12/12 PASS su fe0586ea25c45616960c0032bef168b4034455e7: 608 test Python, 2 skip, test JVM e build Android PASS.
