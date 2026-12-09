# PC1X-144 — Profilo esteso di keymap, selettori DSP e filtro

**GO per l’ispezione strutturale in sola lettura.** Il CLI con `--extended` emette `pc1x-sound-inspection/2`. La keymap principale BE16 e il selettore strutturale DSP coincidono con i riferimenti espansi in 11/11 layer. I due A/B archiviati riproducono un solo campo diverso ciascuno e due restore identici. Due rapporti v1 predefiniti risultano byte per byte identici ai corrispondenti rapporti del CLI 142.

## Proiezione sul firmware PC1 OS 2.02

| Program | Keymap principale | Secondo campo | Selettore DSP | Intero tag `0x40` | Gruppo DSP `0x50`–`0x52` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Solar Lead | 4/4 | 3/4 | 4/4 | 3/4 | 4/4 |
| Classic E Piano | 3/3 | 2/3 | 3/3 | 2/3 | 3/3 |
| Piano & Strings | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| Totale | **11/11** | 9/11 | **11/11** | 9/11 | 11/11 |

Il tag `0x40` di 32 byte comprende il selettore a `+30`. Le 9/11 corrispondenze riguardano il blocco che lo contiene. Il gruppo DSP di 48 byte del 089/116 ancora i layer in ordine. La rotazione dei layer e lo scambio di Program producono 0/11 corrispondenze per questi gruppi. Inversione endian, offset keymap adiacente e byte selettore adiacente producono ciascuno 0/11. Il 5/7 del secondo campo sui due Primary conferma il limite del 091. Il profilo lo espone come slot raw dove la geometria lo consente. Attivazione stereo e assegnazione ai canali restano ignote.

| A/B storico PC1X OS 1.01 | Layer | Cambiamento osservato | Restore |
| --- | ---: | --- | --- |
| Keymap candidata | 1 | Word BE16 `00 AE → 00 B1` (`174 → 177`). Varia solo l’offset 453. | Frame identico alla baseline |
| Filter Coarse candidato | 1 | `F4 → 00` al solo offset 474. I venti campi LFO1/FUN1 restano uguali. | Frame identico alla baseline |

## Contratto ed evidenze

- Il v2 usa 17 ID dell’atlante v0.14 e `structure.dsp_algorithm_selector` per il byte `+180`. Per ogni campo riporta origine, modello/OS/formato/layer, valore raw o motivo dell’assenza, dominio di editing ignoto e prova mancante. I tag nativi delimitano i campi compatti, inclusi DSP1/DSP2 e le coordinate candidate di sorgenti e profondità. Nei rapporti Form 1 si usano le coordinate espanse validate per la relativa geometria.
- Il lookup di famiglia 133 del 108 e il lookup di tabella del 116 sono riferimenti modellati OS 2.02 con i rispettivi testimoni. I nomi PC2 sono riferimenti esterni del loro contesto. L’identità del campione, il routing PC1X, l’effetto audio e i valori legalmente scrivibili rimangono `UNKNOWN`. I diff per layer/ID dichiarano il confronto raw e lasciano ignota l’equivalenza semantica.
- Sette rapporti v2 passano la convalida dello schema e nove hash di input risultano immutati. I file derivati e il verificatore restano locali. Il lavoro non ha richiesto nuovi replay, accessi al dispositivo o modifiche all’app Android.

## Riproduzione

Eseguire dalla radice del worktree con il firmware e la provenienza fissati dal 142. `$firmware` e `$provenance` indicano i rispettivi file locali, `$baseline` e `$variant` le catture del 097.

```powershell
python tools/inspect_sound.py $firmware --factory 'Solar Lead' --provenance $provenance --extended --json
python tools/inspect_sound.py $baseline --compare $variant --extended --json
python -m unittest discover -s tests -p test_inspect_sound.py -v
python tools/run_task_checks.py --base abf56f4f1e1c3dcb4d22b0f998c96136f647dd83
```

Il verificatore `verify-real.py` indicato nel manifest ripete i tre profili factory, le quattro coppie storiche e i due confronti v1. Confronta la geometria con il riferimento PC2 fissato e controlla i pin prima e dopo.

Undici test mirati passati. Gate **12/12** sul commit `84030a3dab0a935c05f2ae39816ca105708c7c41`, con 477 test Python passati, 2 saltati e i tre target Gradle `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` passati.
