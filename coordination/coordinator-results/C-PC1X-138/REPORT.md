# C-PC1X-138 — Clock audio PC1X

Self-review. Sul foglio 3 della scheda Engine, Y2 a 24,576 MHz alimenta il circuito U20 e il filtro T2 sulla rete CLK25. Sul foglio 5 la rete entra in MCLK, pin 1 del DAC U28 AK4382. Il segnale che determina la frequenza dei campioni è DACL_R sul pin 4 LRCK. Sul foglio 2 proviene da MABEL master. [Schema PC1X](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf)

La scheda tecnica riporta, fra gli esempi con questo clock, 32, 48, 96 e 192 kHz. Il rapporto 512 darebbe 48 kHz. Il rapporto 256 darebbe 96 kHz. La sola frequenza di Y2 lascia entrambi i casi possibili. [AK4382, tabelle 2–4](https://www.alldatasheet.com/html-pdf/54941/AKM/AK4382/445/9/AK4382.html)

La ricerca di costanti intere big-endian a 32 bit su indirizzi pari prima della regione nativa delle due immagini non ha trovato i valori elencati nella replica. La ricerca lascia aperte altre codifiche e la configurazione interna del chip. Per ottenere gli Hz dal filtro servono il periodo di lavoro del filtro e la funzione che lega i coefficienti all’uscita di MABEL. Il clock del DAC da solo lascia aperti entrambi. Nessuna prova fisica.

## Replica locale

```python
from pathlib import Path
import os,hashlib
root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
data=(root/"PC1X-153/firmware.bin").read_bytes()
old=(root/"PC1X-063/firmware.bin").read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"

for f,end in [(data,514938),(old,515384)]:
    for hz in (32000,44100,48000,64000,96000,192000,24576000):
        assert all(f[i:i+4]!=hz.to_bytes(4,"big") for i in range(0,end,2))
for divisor in [768,512,384,256,192,128]:
    print(divisor,24576000//divisor)
import pdfplumber,urllib.request,io,hashlib
url="https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf"
content=urllib.request.urlopen(url,timeout=12).read()
assert hashlib.sha256(content).hexdigest()=="4c7ae6eb07fb30fed29196b9ff62361020318c7266fb4f2648830bcec7e6abb5"
doc=pdfplumber.open(io.BytesIO(content))

for page,labels in [(2,["Y2","24.5760MHZ","CLK25"]),(4,["CLK25","U28","AK4382","DACL_R","DACBCLK"])]:
    words={w["text"] for w in doc.pages[page].extract_words()}
    assert set(labels)<=words
print("OK")
```

Per controllare il cablaggio, esaminare le aree (70,600,540,765) del foglio 3 e (60,265,300,410) del foglio 5 in punti PDF dall’angolo superiore sinistro. La replica verifica i riferimenti e l’identità del documento.

Gate documentale 3/3 PASS su c767da7322514acbfdb2a29f2498ec1476a3dbf3. Suite completa e Android NOT RUN.
