# C-PC1X-077 — Review PC1X-161

La [review](../../reviews/PC1X-161.md) si conclude con **`changes_requested`**. PC1X-161 resta non accettato e torna `pending` per una correzione fail-closed dell'identità factory; C-PC1X-077 è invece completato come attività di revisione.

## Risultato

Sono stati riprodotti tre profili OS 1.01 con validazione v1/v2, il pianificatore con quattro intenti/sei requisiti/zero autorizzazioni e due profili di regressione OS 2.02. Le previsioni runtime OS 1.01 restano `unknown`; gli artefatti e gli input fissati corrispondono ai manifest. Immagine alterata, hash errato e OS errato sul formato OS 1.01 sono respinti.

La probe `verify_review.py` rileva però che un profilo OS 1.01 resta valido e viene accettato dal pianificatore se Program e contesti vengono rietichettati insieme con il formato factory OS 2.02, conservando OS e hash OS 1.01. Uscita osservata: `FAIL_IDENTITY_GAP`, exit 1. È il solo criterio della probe non superato; il test ordinario non contiene questa mutazione. La review prescrive il rifiuto dell'associazione incoerente, una regressione dedicata e la ripetizione di probe e gate.

## Verifica eseguita

- Probe: `python coordination/coordinator-results/C-PC1X-077/verify_review.py` con l'ambiente PC1X-062; tre profili rigenerati, planner esatto, due regressioni OS 2.02, zero operazioni autorizzate, difetto di rietichettatura riprodotto.
- Gate su `a63e8d4d8b343b990635696996f19a7ca81551d0`: **PASS 12/12**, 500 test Python raccolti, 498 passati e 2 saltati; test JVM, `assembleDebug` e `assembleDebugAndroidTest` passati. Log locali: `%LOCALAPPDATA%/Temp/pc1x-checks-cy2x4lro`.
- SDK Android esistente configurato per il processo con `ANDROID_HOME` e `ANDROID_SDK_ROOT`. Un primo tentativo senza variabili si è fermato per SDK non configurato; il gate finale è partito da checkout pulito.

I test hanno rigenerato due artefatti storici PC1X-047; le modifiche puramente generate sono state ripristinate dopo ogni gate e non fanno parte della consegna.

## Limiti

Nessuna CI verificata perché GitHub CLI non è installato. Nessun emulatore, test strumentale in esecuzione, tablet, PC1X, MIDI, installazione o scrittura. La build `assembleDebugAndroidTest` è compilazione, non esecuzione su dispositivo. Nessuna modifica all'allowlist: zero campi promossi. Immagini e profili dettagliati restano `local_only`.
