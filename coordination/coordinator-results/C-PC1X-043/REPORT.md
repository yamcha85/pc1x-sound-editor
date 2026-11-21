# C-PC1X-043 — verifica indipendente divergenza branch Android

Data: 2026-11-21. Missione V3; nessun test hardware, MIDI, Gradle o emulatore eseguito in questa verifica.

## Risultato riproducibile
Confronti GitHub `main...branch` eseguiti in questa sessione:

| Branch | Ahead | Behind | Ambito |
|---|---:|---:|---|
| codex/pc1x-036-parameter-catalog | 1 | 74 | catalogo read-only, asset e test |
| codex/pc1x-037-typed-editor | 3 | 69 | include 036, editor sintetico e test |
| codex/pc1x-038-external-patch | 8 | 63 | include 036/037, parser e anteprima JSON, test tablet dichiarati |

Le tre consegne sono ancora `submitted` nella coda Codex; PC1X-009 è `in_progress`, PC1X-018 `pending`. Non è dimostrato che le funzioni Android siano presenti in main. Non promuovere a `accepted` solo sulla base del confronto GitHub.

## Decisione e percorso di integrazione
1. Usare il branch 038 come candidato cumulativo da **aggiornare rispetto a main senza perdere commit concorrenti**; verificare il delta delle tre funzioni 036→037→038 e risolvere conflitti su `Pc1xApp.kt`, `ParameterCatalogPanel.kt`, `build.gradle.kts` e asset generato. Non fondere i tre branch separatamente alla cieca.
2. Codex, proprietario delle attività Android, deve eseguire dopo aggiornamento `assembleDebug`, test JVM, generatore catalogo `--check`, test JSON negativi e test UI su emulatore/tablet; conservare evidenza di output e limiti. Verificare navigazione, ricerca, rotazione, import/export e blocco editabilità dei 56 candidati.
3. Mantenere le funzioni sperimentali in sola lettura o dietro flag, senza API di applicazione reale. Solo dopo test aggiornati, review del diff e CI si potranno accettare 036/037/038 in ordine e integrare su main.
4. Se GitHub Actions non parte, verificare esplicitamente quota/billing; se parte e fallisce un test, correggere l'errore tecnico. Non interpretare genericamente un failure come crediti esauriti.

## Limiti
Verificati metadati di confronto e stati delle code; **non** compilato Android, non verificati screenshot o APK, non verificato il saldo crediti. Allowlist 0/56. Nessuna scrittura PC1X.
