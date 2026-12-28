# PC1X-224 — Simulazione delle continuazioni FUN 61

Il comando `python -m tools.decode_pc1x_layer_firmware 2 1 --fun-step 1 0 20480 100 0` simula una continuazione della funzione 61 con stato basso, ingresso A 20480, ingresso B 100 e word alta precedente zero. Il risultato ipotetico passa allo stato alto e copia 100. Con A=20479 mantiene stato e valore. Lo stato 0 indica la continuazione bassa, 1 l'alta. Soglie e rami sono documentati in C-PC1X-168.

La simulazione richiede un blocco presente con funzione 61, stato valido e word signed entro i limiti. L'output dichiara come ipotesi la chiamata e la corrispondenza dei puntatori agli input; metà bassa, attivazione e runtime restano ignoti. Non modifica il Program, non prevede il suono e non abilita scritture.

Verificati 416 layer, 78 blocchi FUN 61 e 468 simulazioni su soglie, stato invariato e scambio A/B, senza alterare output standard o dati del layer. Testati anche i casi assenti e input invalidi. Nessuna prova fisica. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','ac33d4f2:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
cases = ((0,20479,10,7,0,False,7),(0,20480,10,7,1,True,10),
         (1,12288,10,7,0,False,7),(1,12289,10,7,1,False,7),
         (0,20479,20480,7,0,False,7),(0,20480,20479,7,1,True,20479))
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
            for state,av,bv,held,new,copied,word in cases:
                result = a.simulate_fun61_step(x,num,state,av,bv,held)
                assert (result['new_state'],result['copied_second_input'],result['result_high_word_signed']) == (new,copied,word)
                assert result['result_low_word'] is None
            count += 1
        assert x == before
assert n == 416 and count == 78
print(n,count,len(cases)*count)
```

Gate completo 12/12 PASS su cb5ddaaa50fc99f5435d9a215cf707eb088559a4: 615 test Python, 2 skip, test JVM e build Android PASS.
