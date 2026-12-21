# PC1X-173 — Preregistrazione della UI per punti FX dichiarati

## Base e input

- Task start: `e3d8d813fb3cfde27e752282365074fc0c3027ae`; claim: `7a11e16`; branch `codex/pc1x-173-fx-evidence-ui`.
- Fonti fissate: `evidence/pc1x-program-common-fx-observed.json`, PC1X-157/159/162 e gli attuali `ExperimentalFxInspector` / dump inspector Android.
- L'ispettore esistente mostra già label candidate, ma la vista non espone in modo uniforme la provenienza e la mancata autenticazione del frame. L'implementazione verificherà questo gap nel codice e limiterà le etichette ai tre gruppi del catalogo.

## Predizioni verificabili

1. I soli punti di riferimento mostrati sono quelli dichiarati nel catalogo: selettore FX-A, Mix Chorus nel contesto FX-A 200 e Reverb Time nel contesto FX-B 18.
2. Ogni corrispondenza resta qualificata come riferimento di una serie dichiarata; il frame corrente non acquisisce automaticamente Program/slot/OS/restore/provenienza autenticati.
3. I valori fuori catalogo e i campi non coperti restano raw/UNKNOWN; nessuna modifica a serializer, allowlist o report v1–v3.

## Metodo e budget

- Verificare le tre righe del catalogo e i relativi limiti nei report sorgente; non aprire nuovi dump o ripetere analisi firmware.
- Riutilizzare l'ispettore Kotlin esistente. Se la presentazione Android deve duplicare i punti del JSON, aggiungere un test di parità con il catalogo canonico.
- Usare fixture sintetiche per i test; eseguire il test JVM mirato, test UI pertinenti/Compose se disponibili, build APK e un gate completo `python tools/run_task_checks.py --base e3d8d81` sul nuovo HEAD pulito.
- Budget: un piccolo incremento UI/decoder, test mirati e un gate; nessuna sessione di acquisizione o prova dispositivo.

Nessun dato reale da modificare, nessun invio, hardware, MIDI, audio, installazione o test fisico.
