# PC1X-219 — Simulazione delle sostituzioni Program

Il comando `python -m tools.decode_pc1x_layer_firmware 81 1 --program-source-override 0 127` calcola separatamente le word dei selettori 10–13 assumendo che il flag di sostituzione sia attivo e che i due valori siano quelli forniti. Le word iniziali del Program restano visibili e non vengono modificate. L'output indica che origine e valori runtime sono sconosciuti. Non dimostra che l'override sia attivo né prova il suono. La provenienza statica è in C-PC1X-161.

Verificate tutte le 16.384 coppie contro la conversione Program già disponibile e invariati i risultati preesistenti di 416 layer. Input fuori 0…127 e tipi non interi sono respinti. Nessuna prova fisica, scrittura o payload. Self-review, non indipendente.

## Replica locale

```python
from pathlib import Path
import os,subprocess,types
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder, _program_sources
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','2c18b34:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
n = 0
for program,rows in enumerate(a.programs,1):
    for layer,_ in enumerate(rows,1):
        assert a.decode(program,layer) == b.decode(program,layer)
        n += 1
assert n == 416
block = bytearray(32)
block[0] = 65
for x in range(128):
    for y in range(128):
        block[6],block[10] = x,y
        result = a.simulate_program_overrides(x,y)
        assert result['source_words'] == _program_sources(block,a.source_table)['words_without_external_override']
        assert result['runtime_value'] == 'unknown'
print(n,128*128)
```

Gate completo 12/12 PASS su 6a9faffe62a3169c064af1cccbf226826c494c2a: 610 test Python, 2 skip, test JVM e build Android PASS.
