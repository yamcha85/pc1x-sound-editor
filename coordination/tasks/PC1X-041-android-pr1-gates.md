# PC1X-041 — sbloccare PR #1 Android senza branch aggiuntivi

**P0 · Codex / PC1X Next.** PR https://github.com/yamcha85/kurzweil-pc1x-research/pull/1 ; lavorare **sullo stesso branch** `codex/pc1x-android-integrated-review`, non aprire un altro branch. Dipende da PC1X-040 submitted (consegna sufficiente per avviare verifiche). Nessun merge automatico.

## Esecuzione
1. Aggiornare il branch PR rispetto a main attuale con merge ordinario e preservare ogni modifica concorrente; nessun force push/reset. Verificare `mergeable` della PR e distinguere conflitti da calcolo GitHub in corso. Controllare l'intero diff Android.
2. Risolvere le **tre** anomalie Python segnalate in PC1X-040 con modifiche minime e motivate: priorità P0 in queue validator (non alterare la priorità per aggirare test), path coordinator-task legittimi e test depth JSON (non indebolire fail-closed). Se un test è errato, correggere il test; se codice è errato, correggere il codice. Nessun workaround per far passare test senza sicurezza.
3. Rieseguire suite Python, `gradlew testDebugUnitTest assembleDebug assembleDebugAndroidTest`, catalog generator `--check`, test negativi JSON e regressioni. Raccogliere log/test esatti.
4. Test UI su emulatore o tablet per catalogo ricerca/layer/portrait/landscape, import/export e file chooser roundtrip. Se ADB non disponibile, dichiarare il blocco e non dichiarare QA eseguita.
5. Registrare in `coordination/results/PC1X-041/REPORT.md` e manifest: SHA base/head, mergeability, test e limiti, rischi residui, PR #1. Consegnare `submitted`; il coordinatore deciderà accettazione e merge dopo review. Non cambiare stati di 036/037/038/040.

## Ambito accessibilità
TalkBack e verifiche dedicate con lettore di schermo sono fuori ambito per questa fase, su richiesta dell'utente. Non sono un gate per la PR #1. Restano richiesti i controlli ordinari di funzionamento dell'interfaccia.

## Vincoli
Conservare 56/56 read-only e 0/56 writable, `canApply=false` per patch non provate; niente TX MIDI, SysEx outbound, firmware, device PC1X o prova fisica senza consenso. Main resta stabile. Nessun lavoro su split/loop o AI integrata.


## Istruzione esecutiva del coordinatore — priorità immediata

**Obiettivo unico:** consegnare PR #1 in stato revisionabile, con evidenza riproducibile e senza modificare main. Non aprire nuovi task/branch e non attendere altre istruzioni per attività software autorizzate. Completa PC1X-041 prima di lavori cosmetici o di nuove feature.

**Ordine obbligatorio e criteri di uscita:**
1. Prima di qualsiasi modifica acquisisci HEAD di main e HEAD della PR, confronta commit e diff, poi esegui merge ordinario di main nel branch PR. Se ci sono conflitti, risolvili senza perdere modifiche di altri agenti, documentando file e decisioni. Ricontrolla HEAD remoto prima del push. Non usare force-push. Verifica stato reale della PR dopo aggiornamento, non interpretare un mergeability temporaneamente unknown come conflitto.
2. Esegui la suite Python completa e identifica nominalmente ogni failure. Correggi le tre anomalie note (P0, path dei coordinator-task, JSON depth) alla radice, con test negativi che dimostrino che input profondi non vengono mai accettati/applicati. Non cambiare P0 né allentare le guardie. Se la suite ha nuove failure, includile e risolvile o dichiara blocker preciso.
3. Sul commit definitivo esegui e registra esiti/comandi: Python suite completa, generatore catalogo `--check`, Gradle `testDebugUnitTest assembleDebug assembleDebugAndroidTest`, test negativi JSON. Non usare un vecchio log per dichiarare PASS del nuovo HEAD.
4. Esegui test strumentali reali su tablet/emulatore disponibile per apertura catalogo, ricerca, selezione layer, rotazione portrait/landscape, picker import, annullamento, export/roundtrip JSON e assenza di controlli di applicazione attivi. Registra modello/API, comandi, log e risultati. Se manca dispositivo/ADB, descrivi esattamente blocker e consegna la parte software senza spacciare compilazione per esecuzione; non installare su dispositivi senza autorizzazione specifica.
5. Conferma esplicitamente da codice e test che 56/56 candidati sono read-only, 0/56 writable, `canApply=false`, nessun percorso di MIDI TX/SysEx outbound, nessun editor sintetico raggiungibile dalla sessione reale. Niente hardware PC1X.
6. Aggiorna REPORT.md e manifest nel result_dir di 041 con commit SHA testato, main SHA incorporato, stato mergeability, conteggi PASS/FAIL/SKIP, differenze dal report precedente e limitazioni. Includi link alla PR #1. Non modificare le revisioni/stati di 036/037/038/040, che spettano al coordinatore.
7. Imposta 041 a `submitted` **solo quando** report e manifest riflettono il commit effettivamente consegnato. Se una condizione impedisce di finire, imposta `blocked` con causa tecnica e prossimo passo verificabile. Non lasciare `in_progress` senza progresso.

**Definizione di successo:** PR aggiornata rispetto a main, build Android riuscita, test software senza regressioni non spiegate, safety invariants intatti, QA strumentale documentata oppure blocco esplicito. Il merge in main resta riservato alla review del coordinatore. TalkBack non è un gate.
