# PC1X-164 — Android: ispezione read-only dei profili factory OS1.01 (P0)

## Risultato richiesto e motivazione

Consentire all'ispettore Android già esistente di aprire e mostrare i profili v2 factory PC1X OS 1.01 prodotti da PC1X-161, senza creare un codec o un pannello parallelo e senza abilitare editing. È un incremento diretto dell'editor: porta sul tablet i dati della versione OS riferita dall'utente, mantenendo visibili provenienza e limiti.

Base di pianificazione: `7ea8eff0902b8caea83ff35deabf818a9171d838`. Dipendenze accettate: PC1X-143/145 per decoder, UI e QA Android; PC1X-161 per formato e profili OS 1.01. Non riprendere PC1X-046/054/070/098/099.

## Gap e input disponibili

- `SoundInspectionDecoder` ammette attualmente `observed_form1_expanded_290_232` e `pinned_pc1_os202_primary_compact`, ma non `pinned_pc1_os101_primary_compact`; l'header UI ricadrebbe inoltre su una dicitura Form 1 non corretta.
- Input locali già fissati dal manifest PC1X-161: `%LOCALAPPDATA%/Pc1xResearch/PC1X-161/Solar-Lead.json`, `Piano-and-Strings.json` e holdout `Warm-Grand.json`. Verificare SHA-256 e dimensioni prima dell'uso; non copiarli in Git.
- I tre documenti sono `pc1x-sound-inspection/2`, `editing_authorized=false`, con rispettivamente 4/4/3 layer, 18 campi per layer, soli riferimenti di classe `raw` e tutte le predizioni/istruzioni `unknown`.
- Immagine ufficiale OS 1.01 fissata in PC1X-153: SHA-256 `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`. Per la regressione factory 2.02 resta fissato `36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725`.
- Strumenti e AVD usati da PC1X-143/145; rieseguire soltanto le prove pertinenti all'import/ispezione. Nessun tablet o dispositivo fisico richiesto.

## Passi e perimetro

1. Estendere il decoder esistente con un'unica associazione fail-closed per i formati factory pinned: OS 1.01 + formato 1.01 + hash 1.01; OS 2.02 + formato 2.02 + hash 2.02. Conservare il percorso `observed_form1_expanded_290_232` e i contesti UNKNOWN già supportati, senza attribuire loro nuove capability.
2. Mantenere coerenti Program e contesti dei campi. Su OS 1.01 non ammettere predizioni runtime o istruzioni conosciute ereditate da OS 2.02; i tre profili reali devono conservare tutti gli UNKNOWN e i soli riferimenti raw. Non aggiungere lookup modellati o etichette PC2 ai profili 1.01.
3. Mostrare nell'header una dicitura che distingua il Primary compatto OS 1.01 dal 2.02, insieme a OS e provenienza dichiarata. Nessuna modifica a editing, allowlist, serializer, MIDI, trasporto, planner o navigazione performance.
4. Aggiungere test JVM e Compose mirati usando fixture sintetiche minime o mutazioni delle fixture esistenti, non nuovi dati proprietari in Git. Coprire accettazione 1.01, regressione 2.02/Form1, hash errato, formato/OS incoerenti anche se Program e contesti sono rietichettati insieme, predizioni 1.01 non unknown e conservazione dell'ultimo rapporto dopo rifiuto/annullamento.
5. Provare sull'emulatore l'apertura SAF dei tre rapporti reali locali, uno alla volta, e la navigazione di tutti i layer: 4 Solar Lead, 4 Piano & Strings, 3 Warm Grand. Verificare header, 18 campi, riferimenti raw, UNKNOWN e ritorno dalla schermata. Ripetere un annullamento picker preservando il rapporto aperto. Screenshot e output reali restano `local_only`.
6. Aggiornare `android/docs/USER_GUIDE.md`, `android/docs/FEATURES.md` e limiti/stato pertinenti distinguendo JVM, build, Compose eseguiti, emulatore e hardware non provato.

## Accettazione, controlli e arresto

- I tre profili reali, con hash del manifest 161 verificati, sono importati e navigabili sull'emulatore senza modificare i documenti; nessuna semantica o capability nuova viene dedotta.
- Le identità factory incoerenti e le predizioni OS 1.01 non unknown sono respinte prima di aggiornare lo stato; i rapporti 2.02 e Form 1 già validi continuano a funzionare.
- Test JVM e Compose pertinenti eseguiti; gate completo `python tools/run_task_checks.py` sul nuovo SHA, inclusi test JVM, APK debug e build AndroidTest. La compilazione AndroidTest non va presentata come esecuzione.
- Se l'emulatore o una prova Compose richiesta non è disponibile, non dichiarare il task pronto per integrazione: consegnare il blocco riproducibile su branch separato. Non sostituire la prova con screenshot costruiti o con la sola build.
- Fermarsi all'import/ispezione dei tre profili fissati. Non aprire confronti runtime, nuove ricerche firmware, editing o genericizzazione ad altri formati.

## Deliverable

Report breve e manifest in `coordination/results/PC1X-164/`, con input e artefatti reali `local_only`, hash/dimensioni, SHA testato, comandi, esiti, skip e limiti. Aggiornare soltanto PC1X-164 nella coda. Branch/PR se la verifica Android non è completa; nessun push diretto su `main` da parte dell'esecutore. Nessun hardware, MIDI/TX, installazione su tablet, acquisizione audio, pubblicazione di firmware/dump o promozione di campi. Il task non chiude PC1X-046 e non sblocca PC1X-054.
