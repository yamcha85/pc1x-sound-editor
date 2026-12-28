# PC1X-226 — Sorgente 66 nel lettore del Program

Il lettore espone per la sorgente 66 il collegamento strutturale al ramo interno controller 66 e alla cella +0xa6, verificato nel modello C-PC1X-190. L'annotazione mantiene come non dimostrati l'uso dello stesso canale, la conservazione tra eventi, l'origine fisica e il valore runtime; non attribuisce modificabilità. È presente in quattro ingressi FUN su 416 layer factory; eliminando la nuova annotazione, il confronto col lettore precedente è identico su tutti i layer. Self-review, non indipendente. Nessuna prova fisica o MIDI outbound.

## Replica del confronto

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice del progetto. Le immagini restano locali.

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
exec(subprocess.check_output(['git','show','73a3d12ed150723b810c394b6e055b1acea384c7:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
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
            info = source.pop('controller_note_on_path',None) if source['code']==66 else None
            if source['code'] == 66:
                assert info == {'dispatcher_controller':66,'cell_offset':166,
                                'same_channel':'required_not_verified',
                                'retention_between_events':'unverified',
                                'physical_origin':'unknown','runtime_value':'unknown'}
                c[name] += 1
            else:
                assert info is None
        assert x == y
assert n == 416 and dict(c) == {'fun':4}
print(n,dict(c))
```

Il test sintetico `python -m unittest tests.test_decode_pc1x_lfo_firmware` ha eseguito 31 test con esito PASS.

## Verifica

Gate completo PASS 12/12 su `a066f7512d0c00f1884ea32675e71b4f52e2fab3`: 617 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-0nhq48v8`. Nessuna installazione o prova fisica.
