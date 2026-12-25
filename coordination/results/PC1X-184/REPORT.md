# PC1X-184 — Riferimento raw locale nella preview recipe

**Esito: accettato in self-review, non indipendente.** La preview `research_only` ora può mostrare osservazioni raw candidate da uno snapshot locale già caricato. Il collegamento è solo per ID catalogato: lo snapshot è esplicitamente **non associato alla sorgente della ricetta** e i byte non sono confrontati con il valore dichiarato.

Per gli ID noti l’interfaccia elenca layer, body offset e byte esadecimali come riferimento raw candidato; poiché lo schema non assegna un layer a ogni parametro, mostra i layer presenti senza sceglierne uno. Per uno snapshot assente, ID sconosciuti o osservazioni non disponibili non inventa valori. Cambio, errore o cancellazione dello snapshot azzera la preview precedente.

`target.os_version`, identità Program, semantica, unità, dominio e compatibilità restano non verificati. Non sono stati cambiati schema, catalogo, allowlist, codec o export raw; `canApply` resta `false`, senza diff, staging, serializzazione o mutazione della sessione.

## Verifiche

- Fixture sintetiche a 1 e 4 layer: **23/23 test JVM mirati PASS** (`SoundRecipePreviewTest` 10/10, `ExternalPatchPreviewTest` 13/13). Controllati ID noto/sconosciuto, offset e byte per layer, snapshot assente, claim OS discordante, invalidazione al cambio/clear snapshot, immutabilità del frame e nessun apply.
- Gate `python tools/run_task_checks.py --base 21a05a2a3aa0d799e09a62f563a0287feeef6ad2`: **PASS 12/12**, full scope, sul commit `dc9389c8278201883e1343561f3c288eb48ef317`. Python: `tests=554`, `skipped=2`; controllo Android: PASS. Il gate segnala working tree dirty per i soli artefatti report/review/manifest non ancora committati; il codice testato è committato. `ANDROID_HOME` è stato impostato solo nel processo di verifica; nessun `local.properties` aggiunto.
- Nessun emulatore, runtime tablet, CI, Program reale, dispositivo, installazione, MIDI/SysEx o prova fisica. Branch locale non pubblicato; PR non verificata.

La consegna espone un riferimento raw utile ma non abilita confronto o editing. PC1X-054 resta blocked; PC1X-098/099/070 restano sospesi/bloccati.
