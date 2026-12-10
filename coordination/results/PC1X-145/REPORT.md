# PC1X-145 — Rapporti v2 nell’ispettore Android

**GO per l’ispezione offline v1 e v2 dimostrata nell’emulatore.**

L’area **ADVANCED → PARAMS → ISPEZIONE TIMBRO** apre i rapporti `pc1x-sound-inspection/1` e `/2` con il selettore Android. Il profilo v2 mostra 18 campi per layer, incluse le due word keymap, i selettori DSP, i candidati filtro e le modulazioni. I valori raw, i riferimenti modellati e i riferimenti PC2 hanno sezioni dedicate. Ogni confronto v2 indica l’equivalenza semantica come `UNKNOWN`.

Il decoder convalida i due schemi nello stesso percorso. Controlla gli ID attesi, gli intervalli BE16 e byte, contesto e layer, stato delle evidenze e compatibilità con i valori raw. Ricostruisce le righe del confronto e verifica cardinalità e duplicati. Un rapporto rifiutato o un picker annullato conserva l’ultimo rapporto. L’ispettore opera in sola lettura.

## Limiti d’importazione

I sette rapporti reali v2 del 144 occupano fra 71.309 e 252.591 byte. Il limite v2 di 384 KiB lascia circa il 56% di margine rispetto al rapporto misurato più grande. Il limite v1 resta 64 KiB. I test coprono entrambi i confini in byte UTF-8 e la lettura limitata del flusso SAF.

## Verifiche

Il gate `python tools/run_task_checks.py --base d1a8c284e136bc3d19b1c5a61f78839946b29f87` è passato **12/12** sul commit `c978a3f86aff238bed6da1f3188ceb8f0fb51a73`. Sono passati 477 test Python, con 2 saltati, e i tre target Gradle `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest`, inclusi i 14 test JVM del decoder.

### Import dal selettore Android

I quattro documenti reali hanno superato la prova sul Pixel Tablet AVD isolato con Android 15 (API 35). Gli A/B storici mostrano ciascuno una sola differenza raw e 20 valori di modulazione uguali. Annullare la selezione dopo l’import v1 conserva il rapporto aperto.

| Rapporto importato | Risultato osservato |
| --- | --- |
| v2 factory, Solar Lead OS 2.02 | Quattro layer navigati con keymap, selettori DSP, filtro e riferimenti modellati e PC2 separati. |
| v2 storico, keymap OS 1.01 | Il filtro **Solo differenze** mostra la keymap A candidata `0x00AE → 0x00B1`. |
| v2 storico, Filter Coarse OS 1.01 | Il filtro **Solo differenze** mostra il candidato Filter Coarse `0xF4 → 0x00`. |
| v1 storico, Filter Coarse OS 1.01 | Stesso risultato `0xF4 → 0x00` nella vista v1. |

I documenti importati sono stati verificati con gli SHA-256 dei manifest 143 e 144 prima delle prove. Documenti e screenshot reali restano locali.

I tre test Compose dell’ispettore sono passati sullo stesso AVD. Coprono la schermata v2, la regressione v1 e la navigazione dall’app, compreso il ritorno al viewer SysEx in sola lettura.

L’APK debug e quello strumentale sono nei percorsi Gradle `android/app/build/outputs/apk/debug/app-debug.apk` e `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`. Il manifest registra SHA, dimensioni e percorsi degli artefatti.
