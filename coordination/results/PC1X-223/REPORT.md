# PC1X-223 — Simulazione iniziale FUN 61

Il comando `python -m tools.decode_pc1x_layer_firmware 2 1 --fun-initial 1 16384 100` simula la metà alta della scrittura iniziale del blocco FUN 1 con due word ipotetiche. In questo esempio restituisce 100; sostituendo il primo ingresso con 16383 restituisce zero. La regola statica e la soglia signed sono documentate in C-PC1X-167.

La simulazione richiede un blocco presente con funzione 61 e word signed entro i limiti. L'output segnala che l'esecuzione dell'handler è un'ipotesi; metà bassa, provenienza, attivazione, runtime e comportamento successivo sono ignoti. Non modifica il Program, non prevede il suono e non abilita scritture.

Verificati 416 layer, 78 blocchi FUN 61 e 312 simulazioni su estremi e soglia, senza alterare gli output standard o i layer in memoria. I casi assenti, non compatibili e fuori intervallo sono respinti nei test sintetici. Nessuna prova fisica. Self-review, non indipendente.

## Replica locale

```python
from pathlib import Path
from copy import deepcopy
import os,subprocess,types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','70651619:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
n = count = 0
for program,rows in enumerate(a.programs,1):
    for layer,_ in enumerate(rows,1):
        x = a.decode(program,layer)
        assert x == b.decode(program,layer)
        before = deepcopy(x)
        n += 1
        for num in range(1,5):
            if x['fun'+str(num)].get('function_code') != 61:
                continue
            for av,bv,expected in [(16383,100,0),(16384,100,100),
                                   (-32768,-1,0),(32767,-32768,-32768)]:
                result = a.simulate_fun61_initial(x,num,av,bv)
                assert result['initial_high_word_signed'] == expected
                assert result['initial_low_word'] is None
            count += 1
        assert x == before
assert n == 416 and count == 78
print(n,count,4*count)
```

Gate completo 12/12 PASS su e899373618aa653633703bc5a0483825ec9f508c: 614 test Python, 2 skip, test JVM e build Android PASS.
