# PC1X-183 — Preview locale e bloccata di ricette `research_only`

Owner PC1X Next · Priorità P1. Base/task start `c0c38396303472b1df82d66bfb5154bfb966cd89`; branch `codex/pc1x-183-research-recipe-preview`. Le code non hanno task eseguibili: PC1X-054 resta blocked e quelli sospesi dal proprietario non vengono riaperti. Il checkout parte dal completamento locale PC1X-182; `origin/main` è antenato del task start.

## Obiettivo e perimetro

Estendere il flusso JSON locale Android perché possa validare e mostrare una ricetta conforma a `schemas/sound-recipe-schema.json` come **piano di ricerca esplicitamente non applicabile**. La missione V3 richiede validazione e preview JSON, ma oggi `ExternalPatchPreview` accetta soltanto patch `dry_run` e non interpreta una ricetta.

Stato noto: il catalogo Android ha candidati non semantici/read-only; l’allowlist generale non abilita editing. Nel repository è presente `coordination/results/PC1X-149/brief.json` (brief, non ricetta); non assumere disponibile una ricetta reale e non leggere artefatti privati locali. Usare fixture sintetiche conformi allo schema.

## Passi consentiti

1. Aggiungere un validator Kotlin locale per ricette JSON v0.1, riusando `StrictProposalJson` e rispettando dimensione/nidificazione limitate, chiavi ammesse, tipi e campi richiesti dello schema.
2. Accettare per questa preview solo `installability: research_only`; rifiutare gli altri livelli senza degradarli o convertirli in uno stato meno restrittivo. Tutti i campi `evidence_status`, range, OS, identità, valori e metadati restano dichiarazioni non verificate della ricetta.
3. Collegare un’azione UI esplicita “Preview research recipe” al JSON incollato/importato localmente. Separarla dalla preview patch `dry_run`, preservandone il comportamento.
4. Produrre solo un piano diagnostico: elencare ogni ID e valore dichiarato come input non attendibile, indicare se l’ID corrisponde a un candidato catalogato (sempre `candidate_read_only`) o è sconosciuto, mostrare l’eventuale nota `missing_proof` già presente nel catalogo e spiegare che semantica/dominio/capability non sono verificati. Non dedurre prove mancanti per gli ID sconosciuti; non usare il valore per una scrittura o un diff.
5. Test JVM positivi e negativi per schema, tipo/chiavi/duplicati, stato di installabilità non supportato, ID noti/sconosciuti e conservazione fail-closed. Testare che la preview patch esistente non cambi.

## Limiti di sicurezza e criteri di arresto

- Nessun edit staged, serializer, modifica di `OfflineEditSession`, confronto col frame/snapshot, diff semantico/raw, export Program, MIDI/SysEx, installazione o prova hardware.
- Non promuovere ID candidati né fidarsi di range, evidenze, OS o valori dichiarati nel JSON. Se lo schema o `org.json` non consentono una validazione stretta senza ambiguità, rifiutare il documento e registrare il limite.
- Scope massimo: un validator, un punto UI e test mirati. Non ampliare allo schema brief, al planner Python o ad altri formati.

## Accettazione e consegna

- Ricetta sintetica `research_only` valida → preview locale con ogni parametro ancora non applicabile; ID sconosciuti non spariscono.
- Ricetta malformata, con chiavi inattese/duplicate o `installability` diversa da `research_only` → rifiuto fail-closed, senza piano applicabile.
- Nessun diff o permesso di editing asserito; regressioni `ExternalPatchPreview` assenti.
- Eseguire `python tools/run_task_checks.py --base c0c38396303472b1df82d66bfb5154bfb966cd89` dopo il commit del codice. Il gate Android, i test JVM e le build richieste sono obbligatori; registrare esiti e skip effettivi. Report breve e manifest in `coordination/results/PC1X-183/`; review esplicitamente self-review se fatta dallo stesso agente.

## Gap residuo

Per un diff semantico/raw o una modifica restano necessari valori correnti e codec/semantica/scrivibilità dimostrati nel contesto Program, algoritmo e OS. Questo task non li assume né li sblocca.
