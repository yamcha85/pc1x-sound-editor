# C-PC1X-099 — Reverb Time: esclusione condizionata di una scala affine

**Risultato: una singola relazione affine codice→tempo è incompatibile con i tre punti dichiarati**, anche ammettendo ±0,05 s su ogni etichetta. Self-review, non indipendente. I tre punti derivano dalla stessa serie PC1X-159 e sono condizionati all'attendibilità delle etichette e del contesto riferito; non costituiscono osservazioni indipendenti né misure acustiche.

Per codice 5 → 1,0 s, 14 → 1,9 s e 20 → 3,0 s, una pendenza comune dovrebbe appartenere contemporaneamente a:

- confronto 5→14: **[4/45, 1/9]** secondi per unità raw (circa [0,0889, 0,1111]);
- confronto 14→20: **[1/6, 1/5]** secondi per unità raw (circa [0,1667, 0,2000]).

Gli intervalli sono disgiunti: **1/9 < 1/6**. Pertanto una conversione lineare unica non può spiegare i tre punti con questa tolleranza. Il controllo sintetico lineare `(0,0), (1,1), (2,2)` produce intervalli coincidenti [9/10, 11/10] e non viene respinto.

Riproduzione offline dalla radice del repository, con frazioni esatte e catalogo già pubblico:

```python
import json
from fractions import Fraction as F
from pathlib import Path
d = json.loads(Path("evidence/pc1x-program-common-fx-observed.json").read_text(encoding="utf-8"))
r = next(x for x in d["observations"] if x["id"] == "fxb_sax_chamber_reverb_time")
x = (5, 14, 20)
y = tuple(F(r["points"][str(i)].split()[0]) for i in x)
t = F(1, 20)
def bounds(x0, y0, x1, y1):
    return ((y1-y0-2*t)/(x1-x0), (y1-y0+2*t)/(x1-x0))
a, b = bounds(x[0], y[0], x[1], y[1]), bounds(x[1], y[1], x[2], y[2])
assert a[1] < b[0]
c, e = bounds(0, F(0), 1, F(1)), bounds(1, F(1), 2, F(2))
assert max(c[0], e[0]) <= min(c[1], e[1])
print(a, b, c, e)
```

La tolleranza è un'ipotesi di controllo, non una verifica del comportamento del display. Non identifica la curva corretta né autorizza interpolazione, valori intermedi o scrittura. Il valore per il codice 16 e l'effetto sul suono restano ignoti. Catalogo e allowlist invariati; nessun dispositivo, MIDI, installazione, modifica Program o nuovo dato proprietario.

Gate metadata-only su `a4e21ddc027b0c9dd934ad3916430b2049b4a1b6`: **PASS 3/3**; suite completa e Android NOT RUN. Log `%LOCALAPPDATA%/Temp/pc1x-checks-f8hc7l5q`.
