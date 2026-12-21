# PC1X-175 — Candidato Mix Chorus esclusivamente sintetico

**Esito: accepted in self-review, limitato alla meccanica sintetica.** Una fixture costruita interamente in memoria esegue il round-trip del framing osservato e il candidato raw body+56 `50 → 0`; nessun codice di produzione o file Program reale è stato modificato.

## Consegna

- Task start `d341a064fad6111b71a410cca588d39bb04030f7`; claim `b4f037eab75d85a59df9feb9b97329bf531f16f3`; preregistrazione `8c9f18f36a619e2341c6f3135b04ce6e5114282a`.
- Sorgente testata `7383eacdcbdbdaf014c4232431d45c9aa6817887`, branch locale `codex/pc1x-175-synthetic-fx-candidate`; test introdotto in `dda3431d73b345faff9eb286f307f3c2d3ba8515`.
- Il test JVM usa solo un fixture sintetico in memoria. Un encoder bitwise indipendente crea il baseline; parser e re-encoder accumulator verificano round-trip byte-identico. Il candidato ha la sola differenza body a offset 56; checksum aggiornato, cambi frame esattamente agli offset 89 e 1417, buffer sorgente invariato. Il valore 25 non riceve una reference label e il checksum corrotto è rifiutato.
- `ExperimentalFxInspectorTest`: **9/9 PASS**. Il helper di ricodifica esiste soltanto in test; nessun `.syx` è scritto.
- I report PC1X-147/152/157 sono stati consultati come prerequisiti storici: 147/152 attestano controlli di identità/integrità delle coppie, 157 documenta i punti dichiarati 0/50/100 e i restore della singola serie. Gli input privati non sono stati riletti o rieseguiti; non si aggiunge evidenza storica.
- PC1X-098 resta sospeso. Questo test non crea una ricetta Solar Lead, non implementa un serializer applicativo e non promuove la modifica.

## Verifiche

- `python tools/run_task_checks.py --base d341a064fad6111b71a410cca588d39bb04030f7`: **PASS 12/12**, scope `full`, HEAD pulito `7383eacdcbdbdaf014c4232431d45c9aa6817887`; Python **544 test, 2 skip**; JVM **167 test, 0 failure, 29 skip**; Android **PASS**.
- Il gate ha eseguito build APK Debug e AndroidTest. Nessun test runtime o su dispositivo è stato richiesto o eseguito.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-v_df6t0z`.

## Limiti

Il risultato dimostra soltanto comportamento del packer/parser sul fixture sintetico e il rispetto del punto di riferimento catalogato. Non dimostra che body+56 sia scrivibile, che il candidato sia applicabile a un Program reale, il suo significato acustico, altri valori, compatibilità OS, persistenza o trasmissione. Nessuna review indipendente, CI, accesso a catture private, export, installazione, MIDI, audio o prova fisica. Branch locale non pubblicato; PR non verificata.
