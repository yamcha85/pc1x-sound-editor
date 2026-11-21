# C-PC1X-055 — Audit integrazione Android (2026-11-21)

## Fonti e metodo
Lettura diretta su main di AGENTS.md, missione V3, regole code, protocollo, entrambe le code, ultimi commit e file Android. Diff esaminati per commit 429a16b, 767c352, 189223e. Ricerca Actions associata al commit 429a16b: nessun run PR restituito (NON prova assenza di CI push). Nessuna build locale, test Android o test PC1X eseguito in questa review.

## Progressi reali trovati
- Commit [767c352](https://github.com/yamcha85/kurzweil-pc1x-research/commit/767c3521b3902c5f2ac6cd51dfacd29ae93da1c9): filtri di evidenza catalogo, anteprima backup locale, modifiche test/registry.
- Commit [c5c8957](https://github.com/yamcha85/kurzweil-pc1x-research/commit/c5c8957f3bfda617bdfa1ef7d4100f2d37d01705): irrobustimento envelope backup locale.
- Commit [189223e](https://github.com/yamcha85/kurzweil-pc1x-research/commit/189223e21ba7b3490022afb65571320e4afbc9ee): pannello diagnostica versione/build.
- Commit [429a16b](https://github.com/yamcha85/kurzweil-pc1x-research/commit/429a16b98c02d53868c196a27d2e9e769fc840ab) e [f62188b](https://github.com/yamcha85/kurzweil-pc1x-research/commit/f62188b5791b2835dcc8fb3d24225bef71a0af2b): correzioni test strumentati.
Questi commit sono modifiche reali ma **non costituiscono automaticamente accettazione dei task**.

## Gap confermati su main
1. `Pc1xApp.kt`: `showAllSounds = true` e `advancedTab = "ZONES"` come default. Editor parametri ancora secondario rispetto al browser/performance; contrasta con priorità missione V3.
2. `diffPickerA/B` aprono ancora `LocalOpenDocument`; `ResearchDiffPanel` non è prova di due suoni. Task PC1X-051 pending; nessun report.
3. `SysExVaultCard` espone pulsanti research debug con invio User001, inclusi probe con semantica non verificata. `Pc1xController.sendResearchUser001` impone DEBUG e capture attiva; per alcune varianti richiede fresh capture, ma l'utente può ancora inviare tramite dialog. Evitare che questa funzione sia presentata come trasferimento editor validato; nessun consenso hardware fornito da questo audit.
4. `recallLibraryPreset` invia Program/Control Change; non è serializzazione di parametri profondi. `SoundDesignBriefPanel` è in-memory e non genera Program. `ParameterCatalogPanel` fornisce visibilità/anteprima ma 0/56 editable.
5. Code: PC1X-044 in_progress, 045/047/051 pending; nessun REPORT per 044 o 051. Codex ha fatto commit recenti in aree di 045/046/047/049/050, ma senza aggiornare i relativi task: rischio disallineamento tra codice e governance.

## Azioni ordinate, senza duplicare Codex
- **P0 governance:** Codex riconcili i commit recenti con task 045/046/047/049/050; riporti cosa è completo/parziale e test verificati, con manifest e stato aggiornato. Non approvare sulla sola presenza di commit.
- **P0 prodotto:** completare PC1X-044 con prove offline/limiti, PC1X-051 con flusso A/B senza file picker, senza MIDI TX automatico.
- **P0 release:** completare PC1X-045 con APK installabile e checksum; CI push/PR e test su tablet devono essere documentati, non presunti.
- **P1 UX:** PC1X-049 sposti la navigazione primaria su editor parametri, mantenendo diagnostica e performance accessibili.
- **P0 sicurezza:** rivedere la collocazione dei comandi di invio research DEBUG e rafforzare le guardie per separare il percorso sperimentale da quello di produzione.

## Decisione
Audit statico completato. Nessun task Codex submitted accettato da questa review; nessuna trasmissione MIDI, test fisico, APK o firmware.
