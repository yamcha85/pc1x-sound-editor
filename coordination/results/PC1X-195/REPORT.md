# PC1X-195 — Funzioni di modulazione nei layer Primary

Il lettore locale OS 1.01 accetta `python -m tools.decode_pc1x_lfo_firmware 81 1 --fun` per includere FUN1–4. Il primo layer del Program 81 restituisce, fra gli altri, FUN1 con somma A+B, ingressi 1 e 33 e selettori compilati 8 e 264. La lettura riporta l’assenza del blocco oppure la funzione e gli ingressi. I rami FUN2 e FUN4 sono condizionali. Il significato dei codici sorgente e i segnali a runtime restano ignoti.

Verificati 416 layer, 1029 blocchi e 23 funzioni osservate. Tutti i 52 nomi coincidono con la replica C-PC1X-122. Il confronto integrale con la versione precedente restituisce 416/416 risultati LFO identici. Gate completo su 63eb432, 12/12, 589 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from pathlib import Path
import os, subprocess
from collections import Counter
from tools.decode_pc1x_lfo_firmware import LfoDecoder

root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
paths=[root/"PC1X-153/firmware.bin",root/"PC1X-064/object-provenance-final.json"]
data=[p.read_bytes() for p in paths]
reader=LfoDecoder(*data)
old={}
exec(subprocess.check_output(["git","show","b6a5116:tools/decode_pc1x_lfo_firmware.py"]),old)
baseline=old["LfoDecoder"](*data)
counts=Counter()
functions=set()
layers=0
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        layers+=1
        assert reader.decode(p,l)==baseline.decode(p,l)
        result=reader.decode(p,l,include_fun=True)
        for i in range(1,5):
            item=result[f"fun{i}"]
            raw=tags.get(23+i)
            if raw is None:
                assert item=={"status":"absent"}
                continue
            assert item["status"]==("static" if i%2 else "conditional")
            assert item["function_code"]==raw[1]
            assert item["input_codes"]==list(raw[2:])
            assert item["compiled_selectors"]==[x*8 for x in raw[2:]]
            assert item["function_name"]
            functions.add(item["function_code"])
            counts[i]+=1
assert layers==416 and len(functions)==23 and [counts[i] for i in range(1,5)]==[413,127,386,103]
assert [p.read_bytes() for p in paths]==data
print(layers,counts,len(functions))
```
