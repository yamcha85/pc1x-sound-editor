# PC1X-060 — Semantic Codec Inference Lab

## Nuova osservazione verificabile

Nel **Solar Lead del PC2 Manager 1.1**, i campioni disponibili mostrano **due tratti speculari** tra `Filter Source 1 Depth` con LFO1 e `Filter Max Depth` di Source 2. Il tratto negativo è stato ricavato da quattro valori visualizzati su corpi con un solo campo modificato. Applicando la sua riflessione al tratto positivo, in un campo distinto con riferimento proprio, la regola predice **4 valori su 4**. Nei campioni delle due serie coincidono l'ampiezza del passo e la correzione sull'ampiezza. Questa equivalenza fra i due tratti è la novità rispetto alle precedenti tabelle dei singoli campi.

La stessa relazione concorda con **2 punti su 3** nella serie storica Source 1 con ENV2. Il terzo punto, più vicino allo zero, diverge. Questa è una confutazione dell'estensione lineare a quella serie completa. Sorgente e stato Natural differiscono tra le serie, quindi il confronto non localizza una soglia e non stabilisce quale condizione renda necessario un altro tratto. Lo stesso coefficiente nei due intervalli esterni è una correlazione fra campi, da distinguere da un holdout dello stesso campo. Il report locale conserva formula, codici e valori per una replica indipendente.

## Evidenze riprodotte

| Famiglia | Risultato |
|---|---|
| Filter Coarse, PC2 | Tre valori del primo esperimento hanno prodotto una formula signed con bias nella numerazione delle note. Predetti esattamente i due valori della sessione successiva, da corpi distinti. La tabella enumerativa è compatibile con i valori del fit e resta senza previsione sui due valori nuovi. Il risultato rafforza la mappatura nota e non conta come scoperta. |
| Filter Depth, PC2 | Due tratti speculari compatibili sui campioni esterni. Una terza serie limita la formula. I tre contesti sono stati analizzati separatamente. |
| Pitch Max Depth, PC2 | Sui quattro punti non resta una formula affine fra quelle provate. La discrepanza è già documentata nel precedente rapporto Source 2. |
| DSP2, PC2 | Il confronto SHAPER → DIST è isolato. SHAPER → SW+SHP modifica anche un altro campo ed è escluso dal fit. Due etichette ammissibili non bastano per un codec del selettore. |
| Keymap, PC2 | Due passaggi isolati per due selettori distinti, con due punti per selettore. Non distinguono i possibili codec del campo a due byte. |
| Filter Coarse e keymap, PC1X OS 1.01 | Due coppie storiche rilette tramite il decoder PC1X-059. Sono disponibili i cambi isolati nel corpo. Mancano valori semantici osservati in modo indipendente sullo strumento e le coppie restano fuori dal fit. |

Totale **20 coppie e 10 contesti**. Per Coarse la validazione usa un gruppo di fit e un gruppo storico separato con due osservazioni su corpi nuovi. I due gruppi usano lo stesso Program di partenza e la conclusione resta circoscritta a quel Program e all'editor. Nessuna acquisizione o intervento hardware.

## Riproduzione e verifiche

```powershell
python -m tools.pc1x_discovery.semantic_audit .. "$env:TEMP\pc1x-060-audit"
python -m unittest tests.test_pc1x_semantic tests.test_pc1x_discovery -q
python -m unittest discover -s tests -q
```

La prima riga presuppone il worktree accanto a `research/` e `tmp/` del progetto. I corpi PC2, gli archivi DSP2 e i frame storici vengono controllati tramite gli hash disponibili. La selezione degli esperimenti, le condizioni e i confronti completi sono nel codice dell'audit. Input, diff, report dettagliato e controprova matematica restano in scratch fuori da Git. La consegna include il solo riepilogo aggregato. Le fonti storiche sono le cartelle locali PC2 Filter Coarse, Layer 1 Fields, Modulation, Source 2 e Stereo Keymaps, più i manifest pubblicati di PC1X-006 e PC1X-059.

**26 test mirati superati.** Il report dettagliato e il riepilogo sono validati con JSON Schema. La suite completa ha dato **320 su 321**. L'unico fallimento è `test_coordination_queue.CoordinationQueueTests.test_queue_valid_and_task_files_exist`, già presente nel ramo PC1X-059 e relativo alla risoluzione delle dipendenze fra code. Il test sintetico del modello sbagliato produce due contraddizioni sull'holdout usando un gruppo indipendente.

## Due verifiche offline proposte

1. **Filter Source 1 Depth.** Cercare tra i campioni esistenti una coppia isolata nello stesso contesto LFO1 e più vicina allo zero, con etichette lette nell'editor. Le formule sopravvissute assegnano valori diversi ai codici discriminanti conservati nel report locale. Una corrispondenza restringerebbe i candidati. Un valore incompatibile con tutti indicherebbe che occorre modellare una transizione. Fermarsi alla prima coppia idonea o quando l'archivio è esaurito.
2. **Filter Max Depth.** Cercare una coppia isolata indipendente nello stesso contesto Source 2, preferendo la regione meno coperta. Una corrispondenza con il tratto riflesso fornirebbe supporto aggiuntivo nel campo positivo. Una divergenza delimiterebbe la relazione. Fermarsi alla prima coppia discriminante o quando mancano corpi con etichette verificabili.

## Seguito offline: Filter Depth vicino allo zero

La ricerca nei corpi e negli archivi già disponibili ha trovato le serie note. Alcune schermate mostravano valori più vicini allo zero, ma mancavano salvataggi associabili. Ho quindi acquisito nuove coppie in PC2 Manager 1.1 su una copia del Solar Lead, layer 1, Algorithm 1, 2POLE LOWPASS, Natural OFF, Source 1 LFO1 e Source 2 ON con Depth Data. Wine era isolato, senza rete e con MIDI simulato.

La formula dei punti esterni descrive solo un tratto. Dal campione storico a −600 ct al nuovo campione a −500 ct il passo è di 100 centesimi di semitono. Il passo successivo porta a −450 ct. Sul ramo positivo Max Depth si osserva lo stesso passo verso lo zero tra 500 e 450 ct. Vicino allo zero sono stati osservati passi da 2 ct. I due controlli concordano su **12 confronti speculari su 12**. A 40 ct è stato provato il cambio di segno in entrambi i controlli, con **2 verifiche su 2**. Sono state validate **28 coppie isolate**. I risultati sono circoscritti al Program e alla configurazione dell'editor provati. [Sintesi verificata](depth-followup-summary.json)

I casi in cui l'interfaccia mostrava ancora il valore precedente durante la modifica sono stati verificati chiudendo e riaprendo l'archivio. Tre salvataggi della prima serie sono stati scartati perché il confronto integrale rilevava anche una variazione sulla pagina Pitch. Il ripristino eseguito dal valore riletto di Source 1 e quello di Max Depth coincidono col riferimento su tutto l'archivio.

`python -m tools.pc1x_discovery.depth_followup <percorso-locale>/ledger.json` verifica gli hash, il confronto integrale dei salvataggi, la proiezione sul body e le concordanze tra i due controlli. Il ledger, gli screenshot dopo riapertura, i file binari e i risultati numerici completi sono conservati in locale fuori da Git, sotto `%LOCALAPPDATA%/Pc1xResearch/PC1X-060/depth-2026-11-25`. Due serie nuove dello stesso Program permettono il confronto tra campi e non costituiscono un holdout della formula su un altro Program. L'esatta posizione di ciascun ulteriore cambio di scala e la validità sulla PC1X restano aperte.

I report dettagliati sono validi rispetto agli schemi del Differential Discovery Engine e del Semantic Codec Lab. Dall'ultima riesecuzione risultano 26 test mirati superati e 320 su 321 nella suite completa, con il medesimo errore già noto sulle dipendenze tra code.
