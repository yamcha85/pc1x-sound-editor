# PC1X-237 — Evidenza aggiornamento FUN NONE nel lettore

Il lettore mostra per le FUN codice 70 che il callback, se chiamato, scrive zero nell'intera longword senza dereferenziare i valori delle sorgenti. Attivazione, routing e stato runtime del dispositivo restano sconosciuti, come in C-PC1X-203; non è attribuita modificabilità. L'annotazione compare in 389 blocchi NONE nei 416 layer factory; rimuovendola, il confronto col lettore precedente è identico su tutti i layer. Self-review, non indipendente. Nessuna prova fisica o MIDI outbound.

## Replica del confronto

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice del progetto. Le immagini restano locali.

```python
from pathlib import Path
import os,subprocess,types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();p=(r/'PC1X-064/object-provenance-final.json').read_bytes()
a=PrimaryLayerDecoder(d,p);old=types.ModuleType('old');exec(subprocess.check_output(['git','show','08ca11be60f033dca87b6d94319fb7d8d74dd399:tools/decode_pc1x_layer_firmware.py']),old.__dict__);b=old.PrimaryLayerDecoder(d,p)
layers=0;count=0
for program,parts in enumerate(a.programs,1):
 for layer,_ in enumerate(parts,1):
  x=a.decode(program,layer);y=b.decode(program,layer);layers+=1
  for name in ('fun1','fun2','fun3','fun4'):
   item=x[name];annotation=item.pop('update_if_called',None)
   if item.get('function_code')==70:
    assert annotation=={'result_longword':0,'source_values_read':False,'activation':'unknown','routing':'unknown','device_runtime':'unknown'};count+=1
   else:assert annotation is None
  assert x==y
assert layers==416 and count==389
print('layers',layers,'annotated_NONE',count,'parity PASS')

```

Il test sintetico `python -m unittest tests.test_decode_pc1x_lfo_firmware` ha eseguito 42 test con esito PASS.

## Verifica

Gate completo PASS 12/12 su `0dc08822f42a1807d387cfba0955549543bd50e0`: 628 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-8g4iyjvj`. Nessuna installazione o prova fisica.
