# C-PC1X-079 — Review PC1X-163

La [review](../../reviews/PC1X-163.md) si conclude con **`changes_requested`** per l'identità ambigua del riferimento Program. PC1X-163 torna `pending`; C-PC1X-079 è completato come review.

## Risultati riprodotti

Il verificatore originale ha rigenerato `detail.json` e `summary.json` senza cambiare hash. La probe indipendente conferma 128/128 record Primary identici, 353/355 risorse comuni identiche, ID 241/242 diversi per tre byte agli offset preregistrati, lunghezze invariate e due esclusivi 2.02 delimitati. Controlli su due riferimenti e holdout, confini, scambi e ordine sono coerenti. Nessuna equivalenza runtime/audio o promozione è dedotta.

Il riferimento `program: 118` è però l'indice 1-based del banco, non l'ID originario. La probe restituisce `FAIL_PROGRAM_IDENTITY_LABEL`, exit 1, e richiede `program: "Tripkit/Trashkit"`, `primary_index: 118`, `program_id: 43126` (`0xA876`), layer 2 e risorsa 241 in manifest e summary, con report coerente. Tutti gli altri controlli della probe passano. La correzione è limitata a verificatore, output, report e hash; nessuna nuova ricerca.

## Gate

Gate su `16614923150b8c5ef8b13b66675acbbfa009e8bf`: **PASS 12/12**, 500 test Python raccolti, 498 passati e 2 saltati; `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` passati. Log locali: `%LOCALAPPDATA%/Temp/pc1x-checks-8lqv9okd`. SDK Android esistente esposto al processo con `ANDROID_HOME` e `ANDROID_SDK_ROOT`.

I due artefatti storici PC1X-047 rigenerati dai test sono stati ripristinati e non fanno parte della consegna.

## Limiti

Nessuna CI verificata perché GitHub CLI non è installato. Nessun emulatore, dispositivo, PC1X, MIDI, installazione o esecuzione strumentale. La build strumentale è soltanto compilazione. Nessun replay o disassembly; immagini e diff raw restano `local_only`. Allowlist invariata, zero campi promossi.
