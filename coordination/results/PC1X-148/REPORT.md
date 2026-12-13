# PC1X-148 — Ancora temporale indipendente

**NO-GO per una conversione temporale PC1X.** Il manuale PC1 Rev. B descrive l’attacco del layer pad o Vox e l’accorciamento dell’attacco nei due Solo Flute. Sono indicazioni di fase o direzione dei controller. Mancano il byte di segmento, condizioni di livello e Natural, coppie numeriche codice/tempo e un collegamento al primo punto del calcolo nativo. Il riferimento locale è il manuale, appendice C, voci 014 Piano & Wash, 015 Piano & Vox Pad e 027/028 Solo Flute.

Ho scelto il tempo di Attack1 nel tag 0x21. Sul 115 ho verificato con gli artefatti fissati i due ingressi di riferimento e il riservato. Nei tre casi il writer della word copia il byte del tempo e la perturbazione del livello adiacente cambia soltanto l’altro byte. Il blocco Release1 copiato durante Note On e la finestra successiva di PC1X-120/121 riguardano il percorso già esaurito. Le due basi del 140 restano distinte fra gestore ENVCTRL e lettore dell’impronta. Il riscontro numerico 138 è limitato a moltiplicatori ENVCTRL su PC2, quindi non entra nella predizione su Attack1 PC1X.

Il dato discriminante da acquisire è una traccia PC1X del primo consumer di Attack1 per lo stesso layer e writer, con due codici naturali distinti e un caso riservato, collegata a un riferimento indipendente che stabilisca il risultato atteso. Deve separare livello adiacente, segno/scala/indice, altro layer e ramo Natural. Non è stato possibile fissare una predizione numerica con alternative né aprire una nuova radice. Il gate di ricerca si è fermato con zero istruzioni statiche e zero replay nuovi. Timing audio, unità fisiche e OS 1.01 restano ignoti.

Il verificatore locale `audit-archived.py` controlla cinque hash, cerca tre associazioni direzionali nel manuale e riesegue solo le asserzioni di `verify-variants.py` sui dati salvati del 115. Le prove archiviate non vengono rieseguite. Il manifest conserva hash e percorsi locali.

```powershell
python tools/run_task_checks.py --base e1d88c057c078b6094e50206a2c797cd45e3a9f7
```

Gate **11/11** sul commit `daaba3c91520bf7cdc3b8e80da24dede66f3f795`. Python 485 test passati e 2 saltati. NON ESEGUITO per diff limitato alla documentazione e alla coda.
