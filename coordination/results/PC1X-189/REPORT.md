# PC1X-189 — Provenienza nel classificatore DSP

**Accettato in self-review, non indipendente.** La funzione pura `classify_dsp_combination` indicava che la tupla fosse nel corpus fissato anche quando riceveva un riepilogo sintetico. Ora descrive la presenza o assenza nel riepilogo fornito e chiarisce che la funzione non ne autentica la fonte. La modifica non cambia conteggi, classificazione, supporto, guardie, compatibilità o autorizzazioni. Il loader reale continua a verificare hash e aggregati separatamente.

Test mirato `python -m unittest tests.test_inspect_dsp_domain -v`: **9/9 PASS**, compresi controllo sintetico della descrizione, negativo su tupla assente e replay del corpus locale fissato. Gate completo su `101db166db2e31aa303aafb5c301633f5413eb92`, base `908c722f2dee68cfd3407972de49b24a4919661b`: **PASS 12/12**, Python **566 test, 2 skip**, Android test/build **PASS**; log `%LOCALAPPDATA%/Temp/pc1x-checks-zg1c2nw9`.

Nessun Program modificato, hardware, MIDI, installazione, emulatore o nuova capacità di scrittura. La PR #90 e il ramo di correzione pubblicato restano separati: condividono il task storico PC1X-168 ma hanno implementazioni e risultati diversi; non integrati o sovrascritti. Branch locale non pubblicato, con storia locale a monte da riconciliare.

Gate metadata su `1abe3d89539708f442ccf6202119d22322c8bb1f`: PASS 3/3; full suite e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-s1sv1ky6`.
