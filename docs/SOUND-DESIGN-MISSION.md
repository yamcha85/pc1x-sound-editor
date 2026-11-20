# PC1X — Missione ufficiale v3: editor completo e indipendente dall'AI

**Decisione dell'utente, 15/11/2026. Questo documento prevale sulle roadmap e sulle istruzioni storiche.**

## Scopo del progetto

**Priorità assoluta:** costruire un'app per **tablet Android** che esponga in modo comprensibile e modificabile **tutti i parametri del motore sonoro interno della Kurzweil PC1X che sia tecnicamente possibile controllare**. L'obiettivo è permettere editing profondo di Program, layer, keymap, DSP, filtri, inviluppi, LFO, modulazioni, amp, FX e controller, nella misura realmente supportata da hardware, formato e OS.

**La generazione artistica dei suoni NON è una funzionalità obbligatoria dell'app.** Sarà l'utente a chiedere a **ChatGPT o a un modello AI esterno** quali impostazioni utilizzare, partendo da un artista, brano, registrazione autorizzata o descrizione libera. La nostra responsabilità è **predisporre un'interfaccia completa e un formato dei parametri accurato, verificabile e machine-readable**, con cui un'AI esterna possa interagire senza dover conoscere il formato binario SysEx. Nessun artista (Rudess incluso) è target fisso.

**MCP server:** possibile fase **successiva**, da progettare/valutare **solo dopo** che modello dei parametri, editor locale e operazioni sicure funzionano. Non imporre ora un server, un backend remoto, un LLM integrato né un sistema autonomo di riconoscimento audio.

Il motore che genera il suono resta **quello della PC1X**, non un synthesizer software o plugin audio esterno.

## Ordine di realizzazione — P0 prima di tutto

1. **Discoverability & parameter atlas completo:** inventariare Program/Setup/layer e tutte le capacità di sintesi e FX. Per ogni campo: ID stabile, etichetta, unità, tipo, dominio/enum/range, default ove noto, struttura binaria, algoritmo/layer/OS compatibili, dipendenze, valore corrente, provenienza e confidenza.
2. **Fattibilità ed evidenza:** distinguere parametro presente nel motore, visibile in PC2, leggibile su PC1X, modificabile via pannello, scrivibile in User Program via SysEx e verificato su PC1X reale. Un parametro esistente non è necessariamente modificabile. Mappare esplicitamente i limiti e gli unsupported.
3. **Editor Android orientato ai parametri:** navigazione gerarchica per Program → layer → sorgente/keymap → algoritmo/DSP → filtri → envelope → modulazione → AMP → FX → performance. Ogni parametro conosciuto deve essere **ispezionabile**: valore, rappresentazione e prova; editor attivo SOLO se la modifica è documentata/validata per quel contesto. Per i campi non verificati mostrare motivo del blocco e prova necessaria, **non uno slider che finge controllo**.
4. **Modello di scambio comune per AI esterne:** snapshot JSON/ricetta con parametri, contesto OS e capability; schema e patch strutturate (target ID, valore, condizione, preflight e dipendenze). Contratto stabile usabile via copia/incolla, file locali o in futuro API/MCP. Validare i patch offline e fornire errori leggibili. Non richiedere l'AI per edit manuali.
5. **Editing offline rigoroso:** modello typed + validation, staged changes, diff semantico e raw, undo/redo, versionamento, salvataggio di bozze locali, roundtrip, backup/restore. Il serializer deve modificare solo campi verificati; guardie fail-closed. Nessun outbound MIDI o export installabile per campi non provati.
6. **Connettività e installazione:** dopo verifiche hardware e consenso esplicito, rilettura e caricamento su PC1X reale con sicurezza, compatibilità OS, rollback e prova di persistenza. Gli strumenti di diagnostica read-only restano disponibili.
7. **MCP facoltativo e tardivo:** valutare un endpoint locale che esponga `list_capabilities`, `read_program`, `validate_patch`, `stage_patch`, `diff` e, separatamente e solo con consenso, `apply_to_device`, ma **non implementarlo finché l'editor/codec non sia comprovato**.

## Funzionalità secondarie — decisione del proprietario 20/11/2026

Tutto ciò che non serve direttamente alla scoperta, ispezione, modifica, validazione o trasferimento sicuro dei parametri sonori è secondario. Split/layer di performance gestiti via routing MIDI Android, arpeggiatore, loop/sequencer, demo, preset performance e ottimizzazione della loro latenza non devono sottrarre risorse all'editor. Conservare il codice esistente senza svilupparlo ulteriormente in questa fase; non confondere i layer interni del Program con le zone performance dell'app. Le Setup native e i controller restano pertinenti solo nella misura in cui servono alla configurazione sonora. Trasporto e sicurezza necessari all'editor restano prioritari secondo le dipendenze della missione. Nessuna prova hardware senza consenso specifico.


## Continuità di utilizzo Android

Requisito del proprietario: mantenere main utilizzabile su tablet Android in ogni fase, per quanto tecnicamente possibile. Rilasciare incrementi piccoli e coerenti; nuove funzioni incomplete dietro flag disattivati o in sola lettura, senza rompere navigazione, import, dati locali o funzionalità già supportate. Prima di integrare modifiche Android, eseguire build APK, test JVM e regressioni pertinenti; quando disponibile usare CI/emulatore. Se non verificabile, tenere il lavoro su branch/PR e non dichiararlo pronto. Conservare un APK/commit stabile identificabile e compatibilità di aggiornamento; nessuna installazione o prova hardware senza consenso specifico. La continuità non autorizza TX o editing non verificati né rende prioritarie le funzioni performance. Non dichiarare verificato su tablet ciò che è stato provato solo in CI.

## Definition of Done per il prodotto

- L'utente può **vedere, cercare e navigare ogni parametro identificato**, suddiviso per Program/layer/algoritmo e con stato di accessibilità.
- Può **modificare manualmente tutti i parametri che la PC1X rende effettivamente modificabili in quel contesto**, non semplicemente i knob di superficie.
- Una AI esterna può ottenere un **modello completo di parametri e vincoli** e restituire una configurazione/patch **senza** conoscere il SysEx; l'editor valida e mostra prima di applicare.
- Le modifiche supportate sono riproducibili, salvabili e verificabili sulla PC1X reale con autorizzazione. I campi impossibili/non provati sono esplicitamente marcati e non causano scritture rischiose.
- Non è richiesto che l'app sappia riconoscere artisti, analizzare audio, scegliere parametri automaticamente o generare ricette con un LLM: questi sono compiti di **ChatGPT o di un'AI esterna**.

## Realtà tecnica al 15/11/2026

L'atlante `schemas/pc1x-layer-field-atlas-v0.14.json` elenca **56 campi candidati**, ma `evidence/pc1x-edit-allowlist-matrix-v0.14.json` mantiene **0 campi abilitati per la scrittura generica**. I test isolati OS1.01 e i campioni PC2 non dimostrano compatibilità PC1X universale o OS2.02. Il livello di editing generico reale rimane da dimostrare. La visibilità read-only dell'intero atlante può precedere questa dimostrazione.

## Vincoli permanenti

Nessun firmware flash, patch arbitraria, accesso scrittura Program/PC1X fisica, MIDI/SysEx outbound, test fisico o acquisizione audio senza autorizzazione specifica dell'utente. Non caricare ROM, firmware, raw .syx proprietari, file privati o audio commerciale su GitHub. PC2 ≠ PC1X e test sintetici/CI ≠ test su hardware.

**Governance:** [code separate](../coordination/DUAL-QUEUE-RULES.md) — `coordination/queue.json` per PC1X Next/Codex e `coordination/coordinator-queue.json` per ChatGPT coordinatore. Il coordinatore esegue i propri task possibili e revisiona Codex. Il task `PC1X-035` già in corso può essere completato come prototipo di input/brief secondario: **non** blocca il percorso dell'editor profondo e non giustifica ulteriori lavori AI integrati.
