# PC1X-175 — Candidato Mix Chorus esclusivamente sintetico

**Esito: accepted in self-review, limitato alla meccanica sintetica.** Una fixture costruita interamente in memoria esegue il round-trip del framing osservato e il candidato raw body+56 `50 → 0`; nessun codice di produzione o file Program reale è stato modificato.

## Consegna

- Task start `d341a064fad6111b71a410cca588d39bb04030f7`; claim `b4f037eab75d85a59df9feb9b97329bf531f16f3`; preregistrazione `8c9f18f36a619e2341c6f3135b04ce6e5114282a`.
- Sorgente testata `dda3431d73b345faff9eb286f307f3c2d3ba8515`, branch locale `codex/pc1x-175-synthetic-fx-candidate`.
- Il test JVM usa solo `syntheticFrame()`: round-trip baseline byte-identico; candidato con sola differenza del body a offset 56; body ripacchettato e checksum accettati dal parser; cambi di frame esattamente agli offset 89 e 1417; buffer sorgente invariato. Il valore 25 non riceve una reference label e il controllo con checksum corrotto è rifiutato.
- `ExperimentalFxInspectorTest`: **9/9 PASS**. Il helper di ricodifica esiste soltanto in test; nessun `.syx` è scritto.
- I report PC1X-147/152/157 sono stati consultati come prerequisiti storici: 147/152 attestano controlli di identità/integrità delle coppie, 157 documenta i punti dichiarati 0/50/100 e i restore della singola serie. Gli input privati non sono stati riletti o rieseguiti; non si aggiunge evidenza storica.
- PC1X-098 resta sospeso. Questo test non crea una ricetta Solar Lead, non implementa un serializer applicativo e non promuove la modifica.

## Verifiche

- `python tools/run_task_checks.py --base d341a064fad6111b71a410cca588d39bb04030f7`: **PASS 12/12**, scope `full`, HEAD pulito `dda3431d73b345faff9eb286f307f3c2d3ba8515`; Python **544 test, 2 skip**; JVM **167 test, 0 failure, 29 skip**; Android **PASS**.
- Il gate ha eseguito build APK Debug e AndroidTest. Nessun test runtime o su dispositivo è stato richiesto o eseguito.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-41h8u8fp`.

## Limiti

Il risultato dimostra soltanto comportamento del packer/parser sul fixture sintetico e il rispetto del punto di riferimento catalogato. Non dimostra che body+56 sia scrivibile, che il candidato sia applicabile a un Program reale, il suo significato acustico, altri valori, compatibilità OS, persistenza o trasmissione. Nessuna review indipendente, CI, accesso a catture private, export, installazione, MIDI, audio o prova fisica. Branch locale non pubblicato; PR non verificata.
