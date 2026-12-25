# PC1X-179 — Snapshot JSON read-only di osservazioni raw

**Esito: accepted in self-review, non indipendente.** L’app può copiare o salvare separatamente un JSON soltanto dopo import locale e azione esplicita dell’utente. Il registry esistente resta metadata-only.

## Consegna

- Sorgente testata `18bd797c3baaa34a39a8573ec55cac144194b89f`, baseline `a0a762b17a1fb308da79916c144e5d571c6bc37a`, branch locale `codex/pc1x-179-readonly-raw-json-snapshot`.
- Il nuovo schema v1 contiene hash/checksum del frame, conteggio layer, ID/categoria e coordinate candidate, più byte esadecimali osservati. Modello, OS, identità, interpretazione, unità e dominio sono `UNKNOWN`; accesso `candidate_read_only`.
- Le verifiche sintetiche proiettano 56 candidati su 4 layer (224 osservazioni) e su un frame a 1 layer (56). Coordinate inconsistenti, frame invalido e output oltre 64 KiB sono rifiutati. L’input non viene modificato.
- La copia/salvataggio raw è separata dai pulsanti del registry; l’avviso segnala che clipboard e destinazioni file possono sincronizzarsi. Non si esporta il frame, non si modifica né trasmette un Program.

## Verifiche e limiti

- Test Android mirato `ExternalPatchPreviewTest`: PASS.
- Schema Draft 2020-12: PASS, inclusi casi negativi per valori semantici, contesto OS e capability di scrittura.
- `python tools/run_task_checks.py --base a0a762b17a1fb308da79916c144e5d571c6bc37a`: **PASS 12/12**, full scope, `dirty=false`, su `18bd797c3baaa34a39a8573ec55cac144194b89f`; Python **554 test, 2 skip**. Android **PASS** (`testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest`).
- UI Compose runtime, CI, Program/dump reale, installazione e prove su hardware non eseguiti. Nessuna review indipendente; branch non pubblicato, stato PR non verificato.
- Log gate locale: `C:\Users\Giuseppe\AppData\Local\Temp\opencode\pc1x-checks-0q4pvafe`.

Questo export rende machine-readable byte già osservabili, ma non aggiunge semantica, dominio, compatibilità, scrivibilità o editing. I 56 candidati restano read-only; nessun input proprietario è stato usato.

## Prossimo ostacolo

Lo snapshot non sblocca un controllo editabile. La coda non ha task pronti: PC1X-054 resta bloccato in attesa di contesti reali supportati e della chiusura dell’integrazione review; PC1X-098/099 e PC1X-070 restano sospesi per preferenza esplicita. Riprendere il percorso editor solo con nuova evidenza contestuale verificabile o decisione esplicita del proprietario, senza riaprire questi task sospesi automaticamente.
