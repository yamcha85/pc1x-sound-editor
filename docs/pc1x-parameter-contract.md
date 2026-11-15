# PC1X — parameter contract per editor Android e AI esterne (v0.1)

**Responsabile ChatGPT, 15/11/2026.** Prodotto: **editor parametrico**; il sound design artistico spetta a ChatGPT o ad altre AI. **MCP non viene implementato ora**. Questi contratti definiscono dati locali riutilizzabili anche senza AI; **nessuna scrittura SysEx**.

## 1. Registro di tutti i candidati attuali

`tools/build_pc1x_parameter_registry.py` genera da `evidence/pc1x-edit-allowlist-matrix-v0.14.json` un registro JSON secondo `schemas/pc1x-parameter-registry.schema.json`. Il risultato contiene **tutti i 56 campi candidati**, un ID stabile, categoria di navigazione, scope layer, offset/width solo *candidati*, esempi PC2, provenienza, ambiguità, prova ancora mancante, tipo e accessibilità.

Ogni campo è **`candidate_read_only`** con `can_stage_edit=false` e `can_transmit=false`. Non sono inventati né range PC1X, né unità, né enumerazioni supportate. L'algoritmo di raggruppamento per categoria si basa sul nome e quindi è **solo una proposta per l'interfaccia**, non prova della struttura interna. Non è ancora possibile popolare un catalogo di *tutti i parametri realmente esistenti*, solo di quelli **finora identificati**.

Esecuzione locale: `python tools/build_pc1x_parameter_registry.py --output registry.json`. Il file è metadato generato senza dati privati o SysEx.

## 2. Contratto per la patch AI esterna

`schemas/pc1x-ai-parameter-patch.schema.json` definisce una proposta `dry_run`: identificazione modello, OS, Program, SHA-256 dell'acquisizione di origine, e cambiamenti `parameter_id`, `layer_index`, `expected_current_value` e `proposed_value`. L'AI **non manda byte SysEx**, non inventa offset da scrivere e non comanda il dispositivo. Una patch può essere letta/copiatа come testo o importata da file locale in futuro.

Un **validatore indipendente**, assegnato a C-PC1X-008, dovrà controllare:
- ID esistente nel registro, Program/OS e layer corretti, tipo/dominio realmente dimostrato e dipendenze, snapshot originale e condizioni `expected_current_value`;
- capacità `can_stage_edit` derivata da evidenza/verifica, **non** dal JSON generato dall'AI;
- conflitti fra cambiamenti, duplicati, parametri da altro algoritmo, overflow, effetti collaterali e mapping SysEx non provato;
- **rifiuto completo (fail closed)** finché la write allowlist è vuota. Anche una patch con valori plausibili non è automaticamente applicabile.

## 3. UI editor e roadmap

Il task Codex PC1X-036 dovrà creare la navigazione **Program → Layer → categorie parametri** con filtro/ricerca/dettagli e stato leggibile. Mostrare tutti i candidati disponibili nel registro ma NON trasformare un candidato in slider abilitato. Il task successivo potrà implementare staging locale solo per le capacità che saranno validate. Non confondere Setup/zone esterne con layer interni.

Successivamente si potrà integrare la patch JSON nella UI, **senza alcuna AI nel processo**: un utente può configurare i valori manualmente e una AI esterna può compilare il medesimo formato. Un eventuale server MCP potrà riutilizzare il contratto, ma la sua progettazione è rinviata.

## 4. Definition of Done misurabile

- **Copertura catalogo:** tutti i campi attualmente censiti (56/56) rappresentati, con unknown/OS/algoritmi e provenienza; aumentare il numero solo dopo nuove scoperte.
- **Copertura editing:** proporzione dei parametri realmente editabili e provati su PC1X; oggi **0/56 genericamente approvati**. Non elevare artificiosamente questa percentuale.
- **Contract interoperability:** export snapshot/registry e validazione patch esterne senza dipendere dal produttore AI.
- **Hardware:** installazione/roundtrip/rollback solo a seguito di dimostrazione e consenso esplicito.

[Test del registro](../tests/test_pc1x_parameter_registry.py) · [Missione](SOUND-DESIGN-MISSION.md) · [Allowlist](android-edit-allowlist-evidence.md).

## 5. Validatore di patch esterne (C-PC1X-008)

`tools/validate_pc1x_parameter_patch.py` aggiunge una validazione **offline fail-closed** della forma di una patch proposta da ChatGPT o qualsiasi AI, indipendente dal modello e senza server. Esecuzione: `python tools/validate_pc1x_parameter_patch.py mia-patch.json`.

L'output distingue errori globali e per singolo parametro (schema, strumento, hash, OS, layer, campo sconosciuto, duplicati, condizioni expected/current, intervallo e permessi di editing). Il catalogo è costruito **dalla matrice di prove locale** e il JSON esterno **non può concedere autorizzazioni**. Con allowlist 0/56 una patch non è applicabile, anche se sintatticamente corretta.

Per confrontare la `source_program.sha256` con un vero snapshot serve una fonte locale affidabile che **questo CLI non acquisisce da solo**; un hash dichiarato nel file AI non viene considerato verificato. Il campo OS resta un dato dichiarato e va verificato separatamente. Non viene prodotto SysEx, Program, MIDI o file audio.

[Test automatizzati del validator](../tests/test_pc1x_parameter_patch.py). L'attuale validatore controlla contratti e blocchi, non crea autorizzazioni e non verifica ancora l'intera semantica JSON Schema 2020-12.
