# PC1X-225 — Sorgente 67 e controller interno

Il lettore espone per la sorgente 67 il collegamento strutturale con il ramo interno controller 67 e la cella `+0xa8`, verificato in C-PC1X-174. Specifica che devono ancora essere dimostrati l'uso della stessa struttura/canale e la conservazione del valore fra eventi; origine fisica e valore runtime sono sconosciuti. Non è attribuita scrivibilità.

Confrontati 416 layer: la nuova annotazione compare in 78 ingressi FUN. Rimuovendola, tutti gli altri valori coincidono con la versione precedente. Testati anche i codici vicini 66 e 68. Il collegamento tra eventi è stato dimostrato solo nel modello con conservazione esplicitamente ipotizzata, non sul dispositivo. Nessuna prova fisica. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','9b8ad9db:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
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
            info = source.pop('controller_note_on_path',None)
            if source['code'] == 67:
                assert info == {'dispatcher_controller':67,'cell_offset':168,
                                'same_channel':'required_not_verified',
                                'retention_between_events':'unverified',
                                'physical_origin':'unknown','runtime_value':'unknown'}
                c[name] += 1
            else:
                assert info is None
        assert x == y
assert n == 416 and dict(c) == {'fun':78}
print(n,dict(c))
```

Gate completo 12/12 PASS su f5c3c92c618aa0f4823d3abdac50f8f2006acfee: 616 test Python, 2 skip, test JVM e build Android PASS.
