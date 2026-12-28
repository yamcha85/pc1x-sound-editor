# PC1X-213 — Limiti di dinamica dopo la trasformazione

Il lettore espone l'intervallo a sette bit dopo la trasformazione della dinamica che porta alla classe interna del layer. Distingue l'intervallo matematico dalle possibilità del percorso Note On analizzato, dove zero segue un altro ramo. La curva d'ingresso resta esplicitamente sconosciuta: l'intervallo non è una velocity MIDI dimostrata e non prova l'udibilità. Fonte: C-PC1X-153.

Il controllo degli estremi copre tutte le otto classi. Confrontati 416 layer con la versione precedente, senza differenze negli altri campi. Nessuna prova hardware o scrittura. Self-review, non indipendente.

## Replica locale

```python
from pathlib import Path
import os, subprocess, types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA']) / 'Pc1xResearch'
d = (r / 'PC1X-153/firmware.bin').read_bytes()
p = (r / 'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','31d2c880ed112e30986646430c0b2704f61f774d:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
n = 0
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x,y = a.decode(pi,li),b.decode(pi,li)
        v = x['limits'].pop('velocity_after_mapping_7bit')
        lo,hi = x['limits']['velocity_class']
        assert v['class_interval'] == [lo*16,hi*16+15]
        assert v['traced_note_on_interval'] == [max(1,lo*16),hi*16+15]
        assert x == y
        n += 1
assert n == 416
print(n)
```

Gate completo 12/12 PASS su 911bb00c5b8aa750ac8ab67aed8769874883c075: 604 test Python, 2 skip, test JVM e build Android PASS.
