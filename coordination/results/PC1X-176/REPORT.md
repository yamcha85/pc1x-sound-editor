# PC1X-176 — Byte raw candidati nella vista Parametri

**Esito: accepted in self-review, non indipendente.** Il catalogo Android può mostrare i byte raw del Program importato accanto al candidato selezionato, senza interpretazione sonora o capacità di modifica.

## Consegna

- Task start `eb40e636c876ec6b069d17134a7782a35cbc25a0`; claim `733c838`; sorgente verificata `dc395cf832d424704c38f9123cc29928b5cfea74`, branch locale `codex/pc1x-176-imported-raw-candidates`.
- `OfflineEditSession` conserva una copia privata del body originale validato e legge solo gli indirizzi dichiarati dal catalogo per il layer richiesto. Verifica la geometria `290 + 232·n`, la width candidata (1 o 2) e la copertura del layer/body; proiezioni incoerenti o layer assenti ritornano UNKNOWN.
- Alcuni array del catalogo ripetono lo stesso indirizzo per candidati width 1. La proiezione controlla gli indirizzi distinti e legge ciascun indirizzo una volta; il dettaglio continua a mostrare le coordinate dichiarate. I byte multi-byte restano separati.
- `ParameterCatalogPanel` riceve la sessione selezionata nell'import esistente. Senza import mantiene UNKNOWN; con import mostra raw, coordinate e che identità, modello, OS e applicabilità PC1X restano UNKNOWN. Restano 56 candidati read-only e 0 modificabili.
- Nessun atlante, asset del catalogo, allowlist, semantica, writer, export installabile o trasmissione è stato cambiato.

## Verifiche

- `ImportedCandidateRawValuesTest`: **3/3 PASS** su fixture sintetiche. Confrontati tutti i 56 candidati su quattro layer (224 proiezioni), width 1/2, input invariato, layer assente, offset/width incoerenti e frame con checksum non valido.
- `python tools/run_task_checks.py --base eb40e636c876ec6b069d17134a7782a35cbc25a0`: **PASS 12/12**, scope `full`, HEAD pulito `dc395cf832d424704c38f9123cc29928b5cfea74`; Python **544 test, 2 skip**; Android **PASS**.
- Il controllo Android ha eseguito `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` in modalità offline. L'SDK locale già presente è stato passato tramite variabili d'ambiente limitate al processo; nessun `local.properties` è stato creato o modificato.
- `adb devices -l` non ha mostrato emulatori o dispositivi. Il test Compose è stato compilato nell'APK AndroidTest ma non eseguito.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-j2zb6_d8`.

## Limiti

I byte sono valori osservati alle coordinate **candidate** del body di un frame importato; il checksum prova solo l'integrità del frame secondo il decoder esistente, non l'autenticità del Program né modello/OS, semantica, compatibilità, persistenza o scrivibilità PC1X. Nessun input privato è stato letto. Nessuna review indipendente, CI, installazione, MIDI/SysEx, audio o prova fisica. Branch non pubblicato; stato PR non verificato.
