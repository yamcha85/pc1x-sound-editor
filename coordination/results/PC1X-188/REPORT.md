# PC1X-188 — Ricette di ricerca con scope Program-common

**Accettato in self-review, non indipendente.** La nuova ricetta v0.3 distingue `layer` da `program_common`: l'indice layer è obbligatorio per il primo e vietato per il secondo. La preview riusa il catalogo FX esistente per riconoscere i tre ID osservati e mostrare contesto, provenienza e dipendenze dichiarati. Non attribuisce un valore della ricetta al Program né verifica il contesto locale. ID sconosciuti restano tali; scope incompatibili sono respinti. Catalogo FX assente o malformato blocca la preview v0.3.

Il rapporto diagnostico v0.2 per le sole ricette v0.3 distingue gli FX Program-common, conserva contesto/provenienza dichiarati e segnala contesto non verificato; non contiene valori ricetta, hash o byte raw. Ricette v0.1/v0.2 e rapporto v0.1 restano supportati; nessun controllo di scrittura viene abilitato.

Gate completo `python tools/run_task_checks.py --base 7ea619665b4ff00fff8e66176ece63ed181d8242` su `fb52b39215eeb4db53ff8016be467e90768896a2`, albero pulito: **PASS 12/12**, Python **566 test, 2 skip**, Android `testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest` **PASS**; log `%LOCALAPPDATA%/Temp/pc1x-checks-t8aj0vxt`. Test mirati schema Draft 2020-12: **2/2 PASS**, casi sintetici positivi e negativi. Il primo gate su `f8a17e2` era **FAIL 11/12** per variabile Compose fuori scope; corretto e gate completo ripetuto.

Nessun Program reale, dispositivo, emulatore/runtime, CI, MIDI, installazione o prova fisica. Nessun campo promosso, nessun codec/allowlist/serializer modificato. Osservazioni FX e loro contesti rimangono limitati alle prove precedenti; la nuova ricetta non dimostra dominio o scrivibilità. Branch locale non pubblicato; la lunga storia locale a monte richiede consolidamento e verifica prima della pubblicazione.

Gate metadata su `483be6dbdb9bf09fa0043045799ef2f1bcc34317`: **PASS 3/3**; full suite e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-_80rjues`.
