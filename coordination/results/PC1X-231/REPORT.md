# PC1X-231 — Accesso unificato alle simulazioni FUN

Il lettore locale offre `--fun-simulate FUN A B`, che seleziona la simulazione iniziale già verificata per il codice della funzione nel layer. Le opzioni precedenti restano disponibili. Sono supportati i codici 1, 2, 3, 4, 9, 22, 61, 64 e 70; un codice non supportato, un blocco assente o input fuori dominio vengono respinti. Gli input sono ipotetici e il risultato non prova attivazione, comportamento successivo, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende 917 blocchi FUN con simulazione iniziale: **389 sono il codice 70 denominato NONE**, 528 sono altri codici supportati; altri 112 blocchi hanno codici non supportati e vengono respinti. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Per ciascun blocco supportato è stato controllato un esempio ipotetico contro il risultato atteso. Tre casi CLI e un rifiuto fuori dominio PASS; 36 test mirati PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 122 2 --fun-simulate 1 4660 -1705` restituisce una word alta iniziale ipotetica di 2955. I valori reali delle sorgenti rimangono sconosciuti.

## Replica del corpus

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice del progetto. Le immagini restano locali.

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();u=Counter();expected={1:0,2:-2,3:-1,4:0,9:-1,22:0,61:0,64:0,70:0};n=0
for pi,p in enumerate(a.programs,1):
 for li,_ in enumerate(p,1):
  x=a.decode(pi,li);n+=1
  for number in range(1,5):
   code=x[f'fun{number}'].get('function_code')
   if code is None:continue
   if code in expected:
    y=a.simulate_fun_initial(x,number,-1,1);assert y['function_code']==code and y['initial_high_word_signed']==expected[code] and y['input_origin']=='hypothetical' and y['runtime_value']=='unknown'
    c[code]+=1
   else:
    try:a.simulate_fun_initial(x,number,-1,1)
    except ValueError:u[code]+=1
    else:raise AssertionError(('unexpected support',code))
assert n==416 and sum(c.values())==917 and c[70]==389 and sum(u.values())==112
print('layers',n,'supported_initial_blocks',sum(c.values()),'including_none',c[70],'other_supported',sum(c.values())-c[70],'unsupported',sum(u.values()))
print('supported_distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 su `bc438cb0d7984993513c3882e1279412f347855f`: 622 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-dghihpir`. Nessuna installazione o prova fisica.
