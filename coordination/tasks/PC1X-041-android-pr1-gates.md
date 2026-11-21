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
