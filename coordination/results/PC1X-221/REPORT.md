# PC1X-221 — Costanti di sorgente per fase

Il lettore espone una word costante nel solo percorso di aggiornamento quando il corrispondente slot Note On non è riconosciuto come lettura letterale. Il valore Note On resta `null` e lo stato precisa che il controllo non l'ha risolto. La sorgente non viene classificata come costante universale. La prova della distinzione tra tabelle è in C-PC1X-164.

Confrontati 416 layer: 88 posizioni hanno la nuova annotazione, di cui 76 ingressi FUN con codice 96, 11 sorgenti dell'amplificatore con codici 120 o 252 e una sorgente shape con codice 252. I quattro selettori rilevati sono 96, 104, 120 e 252; il 104 non compare nel corpus. Rimuovendo solo l'annotazione, gli output precedenti coincidono. Nessuna prova fisica o scrittura. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','b9b16393:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
assert a.update_only_constants == {96:0,104:0,120:0,252:0}
c = Counter()
n = 0
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x,y = a.decode(pi,li),b.decode(pi,li)
        n += 1
        sources = []
        for name in ('pitch','amplifier'):
            sources.extend((name,x[name][k]) for k in ('source1','depth_source','source2'))
        for name in ('filter_modulation','shape_modulation'):
            group = x['dsp_candidates'][name]
            if group:
                sources.extend((name,group[k]) for k in ('source1','depth_source','source2'))
        for name in ('lfo1','lfo2'):
            if 'source_detail' in x[name]:
                sources.append(('lfo',x[name]['source_detail']))
        for name in ('fun1','fun2','fun3','fun4'):
            sources.extend(('fun',s) for s in x[name].get('input_details',[]))
        for name,source in sources:
            phase = source.pop('phase_constant',None)
            if source['code'] in a.update_only_constants:
                assert phase == {'update_word':0,'note_on_word':None,'note_on_status':'not_resolved_by_literal_check'}
                assert source['meaning'] == 'unknown'
                c[name,source['code']] += 1
            else:
                assert phase is None
        assert x == y
assert n == 416
assert dict(c) == {('fun',96):76,('amplifier',252):9,('shape_modulation',252):1,('amplifier',120):2}
print(n,sum(c.values()),dict(c))
```

Gate completo 12/12 PASS su f298871c2007af3493921473d722a35a8895c965: 612 test Python, 2 skip, test JVM e build Android PASS.
