# PC1X-220 — Collegamento della simulazione alle sorgenti

L'opzione `--program-source-override A B` collega ora le word simulate alle singole sorgenti 10–13 del layer. Mostra percorso, selettore, word iniziale senza override, word ipotetica e indicazione di differenza. Per `81 1 --program-source-override 0 127` vengono elencate le sorgenti 13 dell'amplificatore e dello shape: la word iniziale è −1310 e quella ipotetica è −1. L'output conserva esplicitamente ignoti l'attivazione del ramo e il valore runtime; è un confronto numerico, non una previsione acustica o una modifica del Program.

Verificati 416 layer e 172 posizioni. Con input uguali ai controlli del Program nessun confronto risulta cambiato; con altri input restano invariati i dati del layer originale. I selettori esterni e i blocchi assenti non sono inclusi. Test sintetici verificano percorsi, valori e assenza di mutazione. Nessuna prova fisica o payload. Self-review, non indipendente.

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
exec(subprocess.check_output(['git','show','9ec3d0f:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
n = count = 0
for program,rows in enumerate(a.programs,1):
    for layer,_ in enumerate(rows,1):
        x = a.decode(program,layer)
        assert x == b.decode(program,layer)
        before = deepcopy(x)
        u,v = x['program_sources']['control_codes']
        same = a.compare_program_overrides(x,u,v)
        alt = a.compare_program_overrides(x,0,127)
        assert all(not z['changed'] for z in same['source_references'])
        assert len(same['source_references']) == len(alt['source_references'])
        assert all(z['branch_activation'] == 'unknown' for z in alt['source_references'])
        for ref in alt['source_references']:
            key = str(ref['source_code'])
            assert ref['initial_word_without_override'] == x['program_sources']['words_without_external_override'][key]
            assert ref['hypothetical_word'] == alt['source_words'][key]
            assert ref['changed'] == (ref['initial_word_without_override'] != ref['hypothetical_word'])
        assert x == before
        n += 1
        count += len(alt['source_references'])
assert n == 416 and count == 172
print(n,count)
```

Gate completo 12/12 PASS su e5025e5ca510ccabfa56dbb06eea709178bdf70a: 611 test Python, 2 skip, test JVM e build Android PASS.
