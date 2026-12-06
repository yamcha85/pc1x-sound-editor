# PC1X-142 — Ispettore offline di timbri reali

**GO per ispezione e confronto in sola lettura.** Il comando `tools/inspect_sound.py` accetta il formato Form 1 espanso già decodificato dagli strumenti di progetto e, in modalità factory, un Program Primary selezionato nell'immagine PC1 OS 2.02 verificata. Ciascun layer mostra i campi LFO1 Phase e Shape e FUN1 Function, Input A e Input B quando il tag è riconosciuto. La struttura JSON usa gli ID dell'atlante v0.14 e ha uno [schema validato](../../../schemas/pc1x-sound-inspection-v1.schema.json).

Le previsioni del compilatore e le osservazioni sulle istruzioni hanno sezioni separate. Il calcolo della word LFO è circoscritto alla griglia PC1X-128 e al caso documentato riservato. I selettori FUN1 usano le prove del primo layer in 133/C073. L'etichetta strutturale ADD.W o SUB.W ha il perimetro di 139. Gli ingressi Form 1 con digest privo di attestazione mostrano modello e OS come UNKNOWN. Il dump Piano & Strings è un PC1X attestato con OS ancora UNKNOWN. I valori raw non stabiliscono significato audio o abilitazione all'editing.

## Esecuzioni su sorgenti reali

| Prova | Risultato |
| --- | --- |
| Solar Lead e Piano & Strings Primary OS 2.02 | Quattro layer ciascuno. LFO1 e FUN1 decodificati in 8/8 layer. Word iniziale 0 e ADD.W nel primo layer di Solar Lead |
| Solar Lead A/B, catture OS 1.01 della prova isolata del 12 novembre | Un solo campo diverso nel layer 1, `filter_coarse_candidate_unverified` da F4 a 00. Tutti i 20 campi LFO1/FUN1 sono uguali |
| Piano & Strings, cattura Form 1 | Quattro layer leggibili, modello PC1X e OS UNKNOWN |
| Verifica di integrità | Cinque SHA-256 prima e dopo identici. Tre documenti JSON validati e due esecuzioni testuali verificate |

Le prove usano i file locali fissati nella [preregistrazione](preregistration.md). Il confronto A/B riguarda il byte archiviato e il suo ID candidato. Scala e controllo reale della frequenza restano da verificare.

## Comandi eseguiti

Dalla radice del checkout, con l'interprete Python usato per la ricerca. `$firmware` è il file locale `PC1X-063/firmware.bin` e `$provenance` è `PC1X-064/object-provenance-final.json`. `$original` e `$variant` sono rispettivamente le catture 1794514187704 e 1794514479749 di `research/captures/2026-11-12-isolated-filter-proof` del workspace.

```powershell
python tools/inspect_sound.py "$firmware" --factory "Solar Lead" --provenance "$provenance" --compare "$firmware" --compare-factory "Piano & Strings"
python tools/inspect_sound.py "$original" --compare "$variant"
```

Gli stessi comandi con `--json` producono il profilo e il diff macchina su stdout. Per un singolo dump Form 1 usare `python tools/inspect_sound.py "<dump.syx>" --json`. L'ispettore non modifica i file sorgente. Il run reale e i risultati aggregati sono riproducibili con lo script locale nel [manifest](manifest.json).

Sette nuovi test coprono processo CLI, schema, identità, cambio isolato, input troncato o errato, OS sconosciuto, layer assente, codice non documentato e perimetro delle previsioni. È passato anche il sottoinsieme mirato di 30 test.
