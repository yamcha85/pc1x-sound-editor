# PC1X-143 — Ispezione timbro in Android

**Consegna in revisione con gap sulla dimostrazione reale nell’emulatore.** L’app apre e confronta i rapporti `pc1x-sound-inspection/1` in sola lettura. Il parser Android ha verificato entrambi i rapporti reali sulla JVM. Il collaudo visivo di questi due file tramite SAF resta da eseguire.

## Guida

1. Generare il rapporto JSON con l’[ispettore CLI](../PC1X-142/REPORT.md) e salvarlo localmente sul tablet o nell’emulatore.
2. Nell’app aprire **ADVANCED → PARAMS → ISPEZIONE TIMBRO**.
3. Toccare **Apri rapporto JSON** e scegliere il documento con il selettore Android.
4. Selezionare Program A o B e un layer da 1 a 4. Il profilo mostra provenienza dichiarata, campi raw, predizioni e istruzione statica in sezioni distinte.
5. In **Confronto raw** usare **Solo differenze** per limitare le righe. Per tornare ai parametri usare Indietro.

## Modifiche

- Accesso SAF offline e parser tipizzato con limite di 64 KiB, UTF-8 rigoroso, controllo di versione, cardinalità, duplicati, range dei raw e coerenza di stato e valori del confronto. Un annullamento o un errore conserva l’ultimo rapporto. Il ViewModel mantiene il rapporto in memoria durante le rotazioni.
- L’area tablet mostra Program, modello, OS e formato dichiarati, layer 1–4, LFO1, FUN1 e il candidato Filter Coarse. Le righe di confronto distinguono raw uguali, diversi e non confrontabili. Un contesto `UNKNOWN` resta privo di equivalenza semantica. Il rapporto importato rimane una dichiarazione e non cambia le capability.
- Otto test JVM mirati e due test Compose verificano import, rifiuto e conservazione, navigazione per Program/layer, filtro, separazione dell’evidenza, ritorno ai parametri e accesso al viewer SysEx. Le fixture Compose sono sintetiche; i test sono inclusi nella QA tablet esistente.

## Risultati

| Controllo | Esito |
| --- | --- |
| `python tools/run_task_checks.py --base 6735544633dac5eaf6a8ae32c86ac4560871a507` | PASS 12/12 su `616cfddb6f55bc2ee07f4e8d24804b2d6998ce09`. Python 473 passati e 2 saltati. Gradle `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` passati, inclusi gli otto test JVM dell’ispettore. |
| CLI 142 e decoder Android su JVM, Solar Lead / Piano & Strings | Due profili, quattro layer ciascuno, 15 differenze raw. Il decoder ha letto predizioni e l’istruzione statica `ADD.W`. |
| CLI 142 e decoder Android su JVM, A/B storico OS 1.01 | Due profili, quattro layer ciascuno. Un candidato Filter Coarse `F4 → 00`, venti campi di modulazione uguali, nessuna predizione o istruzione statica attribuita a OS 2.02. |
| Integrità delle fonti | Quattro hash di input verificati prima e dopo l’esecuzione CLI. Due rapporti sotto 64 KiB e validi secondo lo schema v1. |
| Test Compose con fixture sintetiche | Il run GitHub [Android tablet offline UX QA](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/47708065134) era in corso alla consegna. |
| Demo reale con picker Android | L’SDK locale non disponeva di un’immagine di sistema avviabile. Il download tramite SDK Manager non si è completato. Demo e screenshot reali non eseguiti. |

L’APK debug e quello strumentale sono nei percorsi Gradle `android/app/build/outputs/apk/debug/app-debug.apk` e `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk`. Il manifest identifica gli artefatti locali, i riepiloghi e i percorsi riproducibili. I due JSON reali, il verificatore host e i relativi output restano locali. Nessuna prova fisica o operazione MIDI è stata eseguita.
