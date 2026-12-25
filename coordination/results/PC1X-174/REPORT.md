# PC1X-174 — Riferimenti FX nella vista Program importato

**Esito: accepted in self-review, non indipendente.** La preview del Program importato localmente riusa il pannello FX read-only già introdotto in PC1X-173. L'ispettore legge una copia dei byte originali della sessione; la UI non modifica né esporta il Program.

## Consegna

- Task start `1122941b77a55c8b273ab489282246a99a768b1a`; claim `9971613bacc7428d24bacbced06a00922d4fd7d9`; preregistrazione `f356acb51d8847d60c84e44c36bc97a66a806519`.
- Codice testato `207db6b012f1cc23e203486480d6a1d7186f0110`, branch locale `codex/pc1x-174-imported-fx-panel`; implementazione UI `9d2d162f43f23931b47958e55bfc1343df1e40bf`.
- `Pc1xApp` passa il catalogo canonico già caricato alla vista d'import. Il pannello compare solo se catalogo e frame sono accettati dall'ispettore; catalogo assente/non valido o frame non supportato producono un messaggio esplicito, senza label.
- L'ispettore confronta anche il nome Program raw candidato con il contesto dichiarato: il mismatch non riceve punti FX umanizzati. Il nome, lo slot, OS installato, restore e provenienza non sono autenticati; i punti restano confronti di riferimento, non valori verificati.
- Test sintetici verificano l'importazione, la copia originale non modificata, il passaggio all'ispettore e i casi non supportati/mismatch. Il catalogo non è stato duplicato; serializer, editing e trasmissione non sono stati aggiunti.

## Verifiche

- `ExperimentalFxInspectorTest`: **8/8 PASS**, incluse le nuove prove su import → inspector, frame corto accettato dall'import ma non supportato dall'inspector e nome Program diverso.
- `python tools/run_task_checks.py --base 1122941`: **PASS 12/12**, scope `full`, HEAD pulito `207db6b012f1cc23e203486480d6a1d7186f0110`; Python **544 test, 2 skip**; Android **PASS**. JVM complessivi **166 test, 0 failure, 29 skip**.
- Il gate ha assemblato APK Debug e APK AndroidTest. Il test Compose `ResearchLayerViewTest` è stato compilato, ma non eseguito: `adb devices -l` non ha mostrato emulatori o dispositivi.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-0ntdwz4x`.

## Limiti

Nessuna review indipendente, CI, esecuzione UI runtime/tablet, installazione, MIDI/SysEx, audio o prova fisica. Il branch non è stato pubblicato; stato PR non verificato. Questa consegna non abilita editing o scrittura.
