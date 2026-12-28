# PC1X-212 — Corrispondenza delle sorgenti controller

Il lettore espone il numero del controller per le celle di sorgente verificate in C-PC1X-152. La corrispondenza indica la cella aggiornata dal dispatcher. Il valore effettivo dipende dallo stato e dalle condizioni di attivazione. I rami speciali 5–8 e 10–11 restano aperti.

Verificati 416 layer, esclusione dei rami speciali e parità degli altri valori. Gate completo su 8ab6d5e, 12/12, 604 test Python con due skip, test JVM e build Android PASS. Nessuna prova hardware.

## Replica locale

```python
from pathlib import Path
import os,subprocess,types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
data=(root/'PC1X-153/firmware.bin').read_bytes()
provenance=(root/'PC1X-064/object-provenance-final.json').read_bytes()
reader=PrimaryLayerDecoder(data,provenance)
prior=types.ModuleType('prior')
exec(subprocess.check_output(['git','show','0df944a:tools/decode_pc1x_layer_firmware.py']),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,provenance)
allowed={1,2,3,4,9,*range(12,32)}
for p,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  output=reader.decode(p,l)
  cells=output.pop('controller_source_cells')
  assert cells==sorted(set(cells)) and set(cells)<=allowed
  for group in [output['pitch'],output['amplifier'],output['dsp_candidates']['filter_modulation'],output['dsp_candidates']['shape_modulation']]:
   if group is None:continue
   for name in ('source1','depth_source','source2'):
    source=group[name]
    if source['code'] in allowed:
     assert source.pop('controller_cell')==source['code']
    else:assert 'controller_cell' not in source
  assert output==baseline.decode(p,l)
  assert not output['editing_authorized']
assert 13 in reader.decode(81,1)['controller_source_cells']
print('416 layers, controller source cells and prior outputs verified')

```
