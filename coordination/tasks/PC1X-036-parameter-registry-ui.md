# PC1X-036 — catalogo Android completo dei parametri candidati PC1X

**Owner esclusivo PC1X Next / Codex · Priorità 1.** Dipende da PC1X-022, PC1X-033 già accepted. PC1X-035 è storico e non costituisce prerequisito.

## Obiettivo

Implementare nella vera app Android Kotlin/Compose una **vista gerarchica Program → Layer → categoria → parametro**, con ricerca, filtri, dati raw, esempio PC2/relazioni e pagina dettagli per **tutti i 56 candidati iniziali, con registro estensibile ai nuovi campi**, caricando i dati del generatore del coordinatore `tools/build_pc1x_parameter_registry.py` / schema `schemas/pc1x-parameter-registry.schema.json`. Renderla adatta al tablet e accessibile, senza perdere l'app esistente.

Nella UI ogni voce deve mostrare ID stabile, etichetta, categoria, offset per layer candidato, width, livello evidenza (PC1X documentato vs PC2 osservato vs dato sintetico), OS/Program/algoritmo, unità/range **solo se dimostrati**, e motivo del blocco. **I 56 candidati devono essere tutti ispezionabili ma 0/56 modificabili** finché la allowlist è vuota. Non usare slider finti o selezioni che assumono la semantica PC1X di un campo osservato solo su PC2.

## Implementazione

Integrare anche i controlli documentali supplementari del coordinatore C-PC1X-019–026, separati dalle mappature binarie candidate; non inventare offset o accessibilità.

- Generare/impacchettare il registro statico nel progetto Android con processo ripetibile e verifiche di consistenza sugli ID, non hardcodare i 56 parametri nel composable.
- Eventuale import di un Program catturato su file SAF, solo read-only: associare valori raw **solo quando compatibili con l'osservazione**; non attribuire al registro un OS estratto da byte se non c'è evidenza.
- Messaggi chiari: `candidate_read_only`, `UNKNOWN`, `editing unavailable / missing proof`. Il dato PC2 è un suggerimento, non una promessa PC1X.
- Test JVM modello/parsing e test UI su emulatore se disponibile: visualizzazione di tutti i 56, search/filtro, cambi layer, assenza di controlli edit abilitati, restore nav e niente MIDI.

## Consegna

Codice + test + documentazione e `coordination/results/PC1X-036/{REPORT.md,manifest.json}` con prova di coverage effettivo e limiti; `submitted` finché il coordinatore non approva. Niente SysEx outbound, raw patch, app AI integrata o MCP.
