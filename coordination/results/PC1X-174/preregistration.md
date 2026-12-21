# PC1X-174 — Preregistrazione FX per Program importato

## Base e distinzione di perimetro

- Task start `1122941b77a55c8b273ab489282246a99a768b1a`; claim `9971613bacc7428d24bacbced06a00922d4fd7d9`; branch `codex/pc1x-174-imported-fx-panel`.
- PC1X-173 ha già portato i punti FX nel SysEx Capture Vault. Questo task riguarda solo l'altra schermata: apertura locale SAF → preview offline → `ResearchLayerView`. Non riapre PC1X-018 né i report JSON v1–v3.
- Riusare il medesimo `ExperimentalFxInspector`, asset catalogo e `FxEvidencePanel`; nessun nuovo catalogo, nuova semantica o mapping.

## Predizioni verificabili

1. Un frame sintetico supportato simultaneamente dall'importer e dall'ispettore FX mostra la medesima sezione di riferimento raw/UNKNOWN già usata nel Capture Vault.
2. Un file sintetico accettato dalla preview ma non riconosciuto dall'ispettore FX non produce label; la UI spiega che il confronto FX non è disponibile.
3. La lettura usa solo una copia difensiva dei byte originali della sessione; draft, file sorgente e dispositivo restano invariati.

## Metodo e budget

- Riutilizzare il generatore sintetico della forma Program osservata come modello per una fixture d'integrazione (senza frame reali); creare anche una forma sintetica valida all'import ma non supportata dall'ispettore.
- Aggiungere un test JVM/end-to-end del percorso import → FX inspector e un test Compose della vista integrata; compilare APK e AndroidTest APK e lanciare `python tools/run_task_checks.py --base 1122941`.
- Budget: un incremento UI locale, test mirati e gate completo. Nessuna acquisizione, ricerca firmware o test su dispositivo.

Nessun export installabile, editing, trasmissione MIDI/SysEx, installazione, audio o prova fisica.
