# PC1X-218 — Sorgente 6 e dispatcher condizionale

Il lettore espone per il selettore 6 il ramo diretto verificato in C-PC1X-159: i rami controller 6 e 38 possono aggiornare la cella +0x6e quando il byte a4+0x30 è diverso da 3 e 12. Il ramo 38 combina il valore precedente della cella. I percorsi alternativi e il valore runtime rimangono sconosciuti. Non è attribuita una manopola fisica e non è autorizzata la modifica del Program.

La verifica copre 145 posizioni nei 416 layer factory: 70 amplificatore, 40 filtro, 29 FUN, 5 pitch e 1 LFO. Dopo la rimozione dell'annotazione, tutti gli altri campi coincidono con la versione precedente. Testati anche i codici speciali non risolti. La correzione a C-PC1X-141 è documentata in C-PC1X-159. Nessuna prova fisica. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','af8f019:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
counts = Counter()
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
            info = source.pop('conditional_controller_update',None)
            if source['code'] == 6:
                assert info == {'scope':'direct_branch_only','source_cell_offset':110,
                                'controller_codes':[6,38],'state_byte_a4_0x30_excluded':[3,12],
                                'controller_38_uses_previous_cell':True,
                                'other_paths':'unresolved','runtime_value':'unknown'}
                counts[name] += 1
            else:
                assert info is None
        assert x == y
assert n == 416
assert dict(counts) == {'pitch':5,'amplifier':70,'fun':29,'filter_modulation':40,'lfo':1}
print(n,dict(counts),sum(counts.values()))
```

Gate completo 12/12 PASS su 41716433b44565e764c4b14e5f6bcd6bc27751b1: 609 test Python, 2 skip, test JVM e build Android PASS.
