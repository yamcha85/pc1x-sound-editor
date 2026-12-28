# PC1X-215 — Simulazione con configurazione factory

Il comando `python -m tools.decode_pc1x_layer_firmware 81 1 --factory-velocity 64` legge la curva dalla configurazione factory dell'immagine locale verificata e simula il confronto di dinamica. Per questo esempio seleziona la curva 1, mantiene 64 e produce classe 4. Il risultato specifica che la selezione è una simulazione e che lo stato attivo del dispositivo è sconosciuto. La provenienza dell'ingresso e le altre guardie del layer rimangono ignote. Fonte: C-PC1X-157.

La lettura rifiuta oggetti assenti, duplicati o fuori dai limiti e curve non supportate. Il confronto con la versione precedente su 416 layer e cinque valori ciascuno conferma 2.080 simulazioni equivalenti alla scelta esplicita della curva 1 e nessuna modifica alle altre letture. Test dei rami zero, errori e selettore con dati sintetici. Nessuna prova fisica o scrittura. Self-review, non indipendente.

## Replica locale

```python
from pathlib import Path
import os,subprocess,types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','6bba1fd:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
assert a.factory_velocity_curve == 1
n = 0
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x = a.decode(pi,li)
        assert x == b.decode(pi,li)
        n += 1
        for value in (0,1,16,64,127):
            actual = a.simulate_factory_velocity(x['limits'],value)
            expected = b.simulate_velocity(x['limits'],1,value)
            actual.pop('active_on_device')
            actual['curve_selection'] = 'explicit_simulation_only'
            assert actual == expected
assert n == 416
print(n,n*5)
```

Gate completo 12/12 PASS su 8e0453765c19a4f1a74b05c968efdd7b1fee1cf0: 607 test Python, 2 skip, test JVM e build Android PASS.
