# C-PC1X-101 — Fattibilità dell'emulazione per l'editor

Self-review. Priorità alla conversione dei parametri del pannello. Il simulatore in tools/pc1x_discovery/cpu32_layer_replay.py esegue singole routine con registri e memoria definiti. Una lettura esterna all'immagine e alla memoria di lavoro interrompe la prova. PC1X-118 ha verificato una copia tra celle dell'inviluppo su 2.02. PC1X-171 documenta i collegamenti della scheda e la configurazione 2.02. Per un avvio completo 1.01 servirebbero inizializzazione, periferiche, temporizzazioni e risposte dei chip MABEL e LISA. Per riprodurre il suono servirebbero anche il comportamento del motore e le risorse sonore. Il costo di quella ricostruzione precederebbe la prima prova dell'editor.

## Riscontro sulla via del display

Immagine PC1X-153 OS 1.01, SHA verificato prima e dopo. Ricerca ASCII senza distinzione di maiuscole. Rvrb Time 96, Reverb Time 0, Sax Chamber 2. Controlli Solar Lead e Piano & Strings una volta ciascuno, stringa sintetica assente. Per i due controlli univoci, zero corrispondenze BE32 allineate a due byte sia per l'offset sia per offset +1. Nessuna etichetta FX univoca per il controllo dei riferimenti. Questo metodo copre solo un formato di indirizzo. La scansione C-PC1X-093 dal lato del byte +60 aveva già lasciato irrisolta l'origine del dato.

Per riprodurre, usare l'immagine locale fissata nel manifest PC1X-153.

```python
import hashlib,os,re
from pathlib import Path
src=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch/PC1X-153/firmware.bin'
image=src.read_bytes()
pin='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(image).hexdigest()==pin
for label in [b'Rvrb Time',b'Reverb Time',b'Sax Chamber',b'Solar Lead',b'Piano & Strings',b'PC1X_FAKE_LABEL_991734']:
    hits=[m.start() for m in re.finditer(re.escape(label),image,re.I)]
    refs=[]
    if len(hits)==1:
        for loc in (hits[0],hits[0]+1):
            refs.append(sum(1 for i in range(0,len(image)-3,2) if image[i:i+4]==loc.to_bytes(4,'big')))
    print(label,len(hits),refs)
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

## Decisione

Una prova mirata può discriminare la fattibilità. La nota locale del 9 novembre associa a Sax Chamber i quattro controlli Rvrb Time, HF Damping, Size Scale e Density. Cercare una struttura che li colleghi e confrontarla con gli effetti 17 e 21 della stessa sessione. Se resta ambigua, fermarsi. Se emerge un riferimento univoco, seguire il codice fino alla conversione o alla prima lettura hardware ignota. Solo una routine isolabile e coerente con i quattro punti PC1X-159 giustificherebbe una previsione per 16. Per il singolo valore, la lettura fisica concordata rimane la via più breve. Nessuna esecuzione firmware o prova hardware in questa analisi.

Gate documentale 3/3 PASS su dcf77e333ebb632e995b7889d2c0fe7547e82ae0. Suite completa e Android NOT RUN. Log locale pc1x-checks-y_e7f0wq.
