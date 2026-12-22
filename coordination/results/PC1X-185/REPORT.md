# PC1X-185 — Ricetta v0.2 con binding del frame sorgente

**Esito: accettato in self-review; revisione non indipendente.** Aggiunto `schemas/sound-recipe-schema-v0.2.json` senza modificare lo schema v0.1. La preview Android accetta entrambe le versioni solo in `research_only`; v0.2 richiede hash SHA-256 del frame, conteggio layer e `layer_index` zero-based per parametro.

La preview attribuisce i byte raw candidati del solo layer richiesto esclusivamente quando SHA-256 e conteggio layer dichiarati coincidono esattamente con lo snapshot locale. Hash/count discordanti, snapshot assente, layer fuori conteggio, o ID ignoto non restituiscono byte attribuiti e mostrano uno stato esplicito. Un match dimostra soltanto identità dei byte del frame: non identità Program, OS, semantica, unità, dominio o scrivibilità. Il claim `sysex_metadata.sha256` non sostituisce `source_program.sha256`.

v0.1 mantiene la preview precedente non associata e multi-layer. `canApply` resta `false`; nessun confronto recipe/raw, diff, staging, serializer, modifica allowlist o export congiunto è stato aggiunto.

## Verifiche

- `python -m unittest tests.test_sound_recipe_schema_v02 -v`: **5/5 PASS**, inclusi Draft 2020-12, fixture sintetica valida, hash/count/layer errati, installability non ammessa e proprietà inattese.
- `:app:testDebugUnitTest --tests it.giuseppe.pc1xcontrol.pc1x.SoundRecipePreviewTest`: **14/14 PASS**. Coperti regressione v0.1, layer selezionato, hash/count mismatch, snapshot assente, layer non presente, ID sconosciuto, campi sorgente/layer invalidi, immutabilità del frame/sessione e `canApply=false`.
- Gate `python tools/run_task_checks.py --base 6142bf960070476b0999cb676424a6d33f919421`: **PASS 12/12**, full scope, `HEAD=baac3fd91954714d376aea0237e35206450c440a`, working tree pulito. Python `tests=559`, `skipped=2`; Android gate PASS (`testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest`). `ANDROID_HOME` impostato solo nel processo di verifica.
- Nessun emulatore/runtime tablet, CI, Program o ricetta reale, dispositivo, installazione, MIDI/SysEx o prova fisica. Branch locale, non pubblicato; PR non verificata.

Il passaggio abilita solo un preflight raw legato all’identità binaria dichiarata. Codec, semantica e modifica offline comprovata restano irrisolti; PC1X-054 resta blocked e PC1X-098/099/070 sospesi/bloccati.
