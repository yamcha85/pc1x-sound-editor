# PC1X-214 — Simulazione della curva di dinamica

Il lettore può simulare offline una curva factory esplicitamente selezionata e il confronto della classe dinamica con i limiti del layer. Esempio: `python -m tools.decode_pc1x_layer_firmware 81 1 --velocity-curve 2 58` restituisce valore trasformato 64, classe 4 e confronto positivo. Il risultato non identifica la curva attiva né dimostra l'origine MIDI dell'ingresso o l'udibilità. Per il valore trasformato zero il confronto è `null`, perché il percorso analizzato devia prima del controllo. Le altre guardie del layer restano ignote. Fonte C-PC1X-154.

La simulazione legge i punti dall'immagine locale verificata, rifiuta ID sconosciuti, ingressi fuori 0…127 e risorse non conformi. Verificati 10 oggetti per 128 ingressi, rami zero e valori non validi. I 416 layer restituiscono gli stessi risultati precedenti quando la simulazione non è richiesta. Nessuna prova fisica o scrittura. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','8fc15ffa2820067f8f1314d871a47f57093e0be0:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
count = 0
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        assert a.decode(pi,li) == b.decode(pi,li)
        count += 1
assert count == 416
for cid in range(1,11):
    v = a.velocity_curves[cid]
    assert len(v) == 128 and v[0] == 0 and all(0 < x < 128 for x in v[1:])
    assert all(v[i] <= v[i+1] for i in range(127))
    for i in range(128):
        t = a.simulate_velocity({'velocity_class':[2,5]},cid,i)
        expected = None if i == 0 else 2 <= v[i]//16 <= 5
        assert t['passes_velocity_class_check'] == expected
print(count, len(a.velocity_curves), 1280)
```

Gate completo 12/12 PASS su 3640e80970e307f2a0906e04e7ca1cfdb9193ec2: 605 test Python, 2 skip, test JVM e build Android PASS.
