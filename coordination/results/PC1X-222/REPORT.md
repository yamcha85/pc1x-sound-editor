# PC1X-222 — Celle Note On delle sorgenti per fase

Per i quattro selettori individuati in C-PC1X-166, il lettore riporta l'indirizzo relativo restituito dallo slot Note On quando l'istruzione ha la forma verificata. La base è il registro A4 al momento della chiamata; identità dell'oggetto, writer e valore restano sconosciuti. Lo zero della fase di aggiornamento non viene esteso a Note On. Non sono autorizzate modifiche.

Confrontati 416 layer e 88 posizioni; tutte le altre letture sono identiche alla versione precedente. Testati slot corretti e slot alterati. Nessuna prova fisica. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','77f36a36:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
expected = {96:148,104:172,120:138,252:136}
assert a.note_on_cell_offsets == expected
c = Counter()
n = 0
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x,y = a.decode(pi,li),b.decode(pi,li)
        n += 1
        sources = []
        for name in ('pitch','amplifier'):
            sources.extend(x[name][k] for k in ('source1','depth_source','source2'))
        for name in ('filter_modulation','shape_modulation'):
            group = x['dsp_candidates'][name]
            if group:
                sources.extend(group[k] for k in ('source1','depth_source','source2'))
        for name in ('lfo1','lfo2'):
            if 'source_detail' in x[name]:
                sources.append(x[name]['source_detail'])
        for name in ('fun1','fun2','fun3','fun4'):
            sources.extend(x[name].get('input_details',[]))
        for source in sources:
            if 'phase_constant' in source:
                info = source['phase_constant'].pop('note_on_cell')
                code = source['code']
                assert info == {'base':'a4_at_source_call','offset':expected[code],
                                'object_identity':'unknown','writer':'unknown'}
                c[code] += 1
        assert x == y
assert n == 416 and dict(c) == {96:76,120:2,252:10}
print(n,sum(c.values()),dict(c))
```

Gate completo 12/12 PASS su 0550a3419c2c597f7a939ccc7fac895cbcf53505: 613 test Python, 2 skip, test JVM e build Android PASS.
