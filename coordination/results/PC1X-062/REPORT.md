# PC1X-062 — Analisi dei preset Primary di fabbrica

Il miner ha delimitato tutti i **128 Program** Primary dell'aggiornamento OS 2.02 e ha rilevato **416 finestre** attorno ai descrittori DSP. Le lunghezze dei record assumono 96 valori distinti. Tra descrittori consecutivi sono state osservate 18 distanze distinte. Solo una delle 288 coppie consecutive si trova a distanza 232, il passo del dump espanso usato nelle catture di riferimento.

| Finestre rilevate per record | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| Record | 7 | 19 | 37 | 65 |

## Metodo e copertura

- Il miner riusa il framing verificato sui 31 blocchi in PC1X-061, con SHA-256 dell'archivio, verifica della ricodifica e controllo dell'indirizzo di ciascun blocco. La catena dei record controlla ID consecutivi, lunghezze, terminazione e unicità dei nomi e il confine con la serie successiva.
- Solar Lead e Piano & Strings riproducono in ordine 8 finestre su 8 delle catture archiviate. Ogni confronto copre il descrittore da 48 byte e 32 byte precedenti. Lo scambio delle catture fra i due Program, le 46 permutazioni alternative dei layer e i cinque ordini alternativi dei marcatori danno zero riscontri. La ricerca nelle altre posizioni richiede marcatori ordinati, finestre entro il record senza sovrapposizioni, un byte di controllo precedente e un terminatore derivati dalle due catture. Tutti i record soddisfano questi controlli. La copertura misura le finestre riconosciute dalla regola. I byte tra le finestre e i confini completi dei layer di fabbrica restano da identificare.
- Il dataset confronta separatamente due byte strutturali dell'intestazione e i primi 16 posizionati dopo il nome. Sono invarianti rispettivamente uno e due byte. Il prefisso dopo il nome è una finestra posizionale la cui attribuzione a Program-common o al primo layer rimane aperta.
- Nelle 80 posizioni confrontate per finestra, 17 sono invarianti e 28 coincidono con posizioni già coperte dall'atlante v0.14 o dal candidato algoritmo già documentato. Il byte candidato dell'algoritmo raggruppa le finestre in tre insiemi da 219, 194 e 3. Il dataset registra, per insieme, il minimo, il massimo e il numero di valori osservati per posizione, oltre alle frequenze congiunte dei candidati selettori DSP1 e DSP2. L'insieme di tre finestre è troppo piccolo per lo screening. I raggruppamenti e gli intervalli descrivono soltanto questo banco.

## Screening dei candidati

Le due catture sono state usate per l'ancoraggio strutturale. Per lo screening statistico, i Program sono stati divisi per numero di record in 101 di scoperta e 25 riservati al riscontro, pari a 329 e 79 finestre. Dopo la deduplicazione contro l'atlante e l'esclusione delle posizioni invarianti nel gruppo di scoperta, restavano 35 posizioni variabili. La regola cerca un codice costante distinto tra almeno due gruppi del candidato algoritmo, con almeno otto Program indipendenti per gruppo nella scoperta e almeno quattro nel riscontro. Le permutazioni riassegnano le etichette per Program entro gruppi con lo stesso numero di finestre. I dati provengono da un unico banco firmware.

**Zero nuovi candidati.** Nessuna posizione ha soddisfatto il criterio nel gruppo di scoperta. Anche i 32 controlli permutati danno zero riscontri. I test sintetici esercitano i casi in cui il metodo recupera un'associazione, la respinge sul gruppo riservato o la riconduce al numero di finestre. L'ipotesi di un passo fisso di fabbrica pari a 232 è respinta dai confini osservati. Restano da verificare le associazioni meno rigide, i campi fuori dalle finestre, il significato dei dati, i limiti ammessi, la compatibilità con OS 1.01 e la scrivibilità.

## Verifiche offline successive

1. Tracciare nel codice OS 2.02 la lettura del candidato algoritmo e di Filter Coarse a partire dai descrittori ancorati. Fermarsi dove l'accesso o la trasformazione non siano attribuibili.
2. Verificare su record con uno e quattro descrittori se i prefissi e gli intervalli variabili contengano un indicatore di lunghezza o di conteggio. Ricavare la regola su un sottoinsieme distinto e accettarla solo se predice i confini sui Program riservati senza usare i marcatori DSP.

## Riproduzione e verifica

Eseguire i comandi dalla radice del worktree. Il [riepilogo aggregato](summary.json) identifica i tre ingressi tramite hash.

```sh
python -m tools.pc1x_discovery.factory_miner path/to/PC1X_COMB202.zip path/to/solar.syx path/to/piano.syx
python -m tools.pc1x_discovery.factory_miner path/to/PC1X_COMB202.zip path/to/solar.syx path/to/piano.syx --local-output path/outside/git/primary-v1-local.json
python -m unittest tests.test_pc1x_factory_miner tests.test_pc1x_preset_alignment tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware -q
python -m unittest discover -s tests -q
```

La prima modalità emette solo metadati aggregati. La seconda salva anche il dataset dettagliato in un nuovo file fuori da Git. Gli output reali passano entrambi lo [schema Draft 2020-12](../../../schemas/pc1x-factory-mining.schema.json). Una seconda esecuzione senza dataset ha riprodotto il riepilogo.

Sono passati **52 test mirati su 52** e **340 test su 341** nella suite completa. L'unico errore, già riprodotto sul commit di partenza, è `test_coordination_queue.CoordinationQueueTests.test_queue_valid_and_task_files_exist`. Il test confronta le dipendenze con gli ID di una sola coda. La relativa correzione è gestita in PC1X-056. Le prove sono state eseguite offline.
