# PC1X-063 — Tracciamento CPU32 nell'aggiornamento OS 2.02

L'audit ha ricostruito la mappa di codice per cinque blocchi dell'aggiornamento, 55 tabelle di salto indicizzate e un meccanismo di registrazione e chiamata indiretta. Il risultato operativo è un tracciatore che distingue un indirizzo effettivamente ricostruito da un offset coincidente. Il collegamento fra un descrittore Primary e la funzione che interpreta Filter Coarse resta aperto.

## Mappa e confine fra codice e dati

Il [tracciatore](../../../tools/pc1x_discovery/cpu32_trace.py) ricostruisce l'immagine con il framing verificato in PC1X-061 e parte dagli indirizzi dei blocchi. L'avvio della decodifica richiede una coppia prologo/epilogo raggiungibile con lo stesso registro `LINK/UNLK` o la stessa maschera `MOVEM`. Il percorso segue i rami e le chiamate a partire da quelle entrate. Capstone 5.0.7 in modalità M68020 big-endian copre il sottoinsieme di istruzioni usato dall'audit. Le estensioni sconosciute e i trasferimenti irrisolti delimitano la copertura. I 128 record Primary e 393 record adiacenti delimitati per intestazione, lunghezza e nome sono esclusi dalla decodifica come dati.

| Controllo della mappa | Mappa dei blocchi | Otto traslazioni di controllo |
| --- | ---: | ---: |
| Trasferimenti assoluti decodificati con destinazione in codice raggiunto | 19 | da 0 a 11 |
| Trasferimenti assoluti decodificati con destinazione a un prologo bilanciato | 6 | 0 |
| Istruzioni con indirizzi assoluti che raggiungono testo diagnostico riconoscibile | 17 | da 0 a 3 |

La mappa è corroborata per il codice raggiunto nei blocchi 3–7. L'audit individua 711 entrate con prologo verificato, 1.754 entrate raggiunte e 55.670 istruzioni distinte. Nel percorso si osservano 5.060 siti di chiamata relativa. La mappa non copre il percorso di reset, gli overlay o gli indirizzi di tutti gli oggetti a runtime.

## Caricamento, tabelle e dispatch

- Nel grafo di chiamate, una routine che referenzia testo relativo a Program raggiunge una routine legata a un messaggio di caricamento in otto passaggi e una routine con diagnostica sugli algoritmi in nove. Due routine con riferimenti SysEx raggiungono la stessa diagnostica. I riferimenti sono operandi decodificati. Le etichette derivano dal testo e descrivono piste sul ruolo delle routine. Il grafo stabilisce i collegamenti fra chiamate.
- Il tracciatore espande **55 tabelle di salto con 612 celle** a partire da un confronto unsigned, un ramo di default, una lettura indicizzata e un salto relativo. Ogni destinazione è raggiunta dal grafo. Un ingresso nella parte centrale di un'istruzione o un ramo che salta il controllo dell'indice invalida il riconoscimento.
- L'audit individua 56 sequenze con cinque puntatori consecutivi a routine decodificate. Il codice referenzia 32 intestazioni. In tre siti, due intestazioni sono passate come primo argomento sullo stack a una routine comune, che le memorizza nello stesso slot relativo ad `A5`. Due siti appartengono a routine del percorso Program → diagnostica algoritmi. Il [ricostruttore](../../../tools/pc1x_discovery/cpu32_objects.py) segue la lettura di quello slot, la lettura della cella della struttura e la chiamata indiretta. Per le due intestazioni registrate rileva **34 siti di dispatch condizionale**, due indici di metodo e quattro destinazioni distinte. La scelta della struttura attiva rimane una condizione a runtime. I ruoli dei metodi, inclusa l'eventuale funzione nell'elaborazione sonora, restano da attribuire.

## Filter Coarse e separazione delle evidenze

1. **Struttura del dato.** PC1X-059 isola il byte candidato nel dump espanso. I riferimenti verificati in PC1X-061 e PC1X-062 lo localizzano a distanza +2 dal marcatore nel descrittore di fabbrica. L'audit riproduce 128 Program, 416 finestre e otto finestre identiche alle catture di riferimento.
2. **Provenienza del puntatore.** Il [tracciatore di memoria](../../../tools/pc1x_discovery/cpu32_memory.py) trova sette coincidenze numeriche con indirizzi del byte candidato, prive di un accesso dimostrato. Sei codifiche alternative di indici di record, comprese varianti relative, ribasate e in unità di word, danno zero tabelle di tre riferimenti consecutivi nei formati esaminati. Due anelli di copia risultano dal flusso di codice. La sorgente di nessuno è riconducibile ai record Primary. Sono state esaminate anche costanti, puntatori caricati, slot esterni e chiamate indirette con provenienza locale.
3. **Conversione.** Ci sono 36 letture compatibili con il displacement +2 e 11 con estensione di segno immediata. Nessuna delle 11 è seguita da un'aggiunta o sottrazione immediata sullo stesso registro. I controlli +1 e +3 danno 53 e 16 corrispondenze. In nessun caso il registro base è ricondotto a un descrittore noto. Il fit signed con bias osservato in PC1X-060 vale per PC2 Manager. Per la PC1X le ipotesi di valore signed, valore unsigned e lookup restano aperte, così come codifica, unità, limiti e dipendenze.
4. **Famiglie.** La stessa ricerca è applicata ai selettori DSP, alle profondità del filtro, alla keymap e a tutti i campi dell'atlante che ricadono nella finestra riconosciuta. Tra le 35 posizioni ancora senza classificazione, 20 hanno almeno un riscontro di displacement, tutti senza un puntatore ancorato. I campi di inviluppo, LFO e modulazione privi di una finestra o di un accesso dimostrato restano da attribuire. Il report locale indicizza i riscontri per posizione, larghezza e sito di codice.

L'audit ha prodotto **zero interpretazioni di parametro verificate** e dispone di zero osservazioni semantiche indipendenti della stessa versione. I riscontri di PC2 e delle catture PC1X OS 1.01 rimangono separati. L'allowlist di scrittura è invariata.

## Riproduzione

Dalla radice del worktree, con Python 3.12, Capstone 5.0.7 e gli ingressi identificati dagli hash nel [riepilogo aggregato](summary.json).

```sh
python -m tools.pc1x_discovery.cpu32_parameter_audit path/to/PC1X_COMB202.zip path/to/solar.syx path/to/piano.syx
python -m tools.pc1x_discovery.cpu32_parameter_audit path/to/PC1X_COMB202.zip path/to/solar.syx path/to/piano.syx --local-output path/outside/git/evidence-v1.json
python -m unittest tests.test_pc1x_cpu32_audit tests.test_pc1x_factory_miner tests.test_pc1x_preset_alignment tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware tests.test_disassemble_candidates -q
python -m unittest discover -s tests -q
```

Il comando emette conteggi e hash. Con `--local-output` salva anche una mappa navigabile con indirizzi, percorsi, celle di dispatch e prove di provenienza. L'opzione `--claims` accetta una lista JSON locale con `os_version`, `image_sha256`, `field`, `scope`, `load` (sito di istruzione e indirizzo del dato), `flow` (sequenza di indirizzi di istruzione) e `interpretation`. Il validatore verifica identità dell'immagine, accesso ancorato e adiacenza nel flusso di una routine. Mantiene separate le interpretazioni in conflitto e classifica i percorsi ammessi come evidenza statica.

I 12 test nuovi usano istruzioni e tabelle sintetiche originali. Coprono mappa errata, dati scambiati per codice, controlli di indice mancanti, salti indiretti irrisolti, registrazione e chiamata di metodo condizionale, accessi con provenienza ambigua, copie e conflitti di interpretazione o versione. Sono passati **65 test mirati su 65** e **352 su 353** nella suite completa. L'unico errore resta `test_coordination_queue.CoordinationQueueTests.test_queue_valid_and_task_files_exist`, relativo alle dipendenze tra code e già documentato in PC1X-062.

## Due verifiche offline successive

1. Seguire i quattro metodi recuperati a partire dagli argomenti delle chiamate condizionali. Prima di attribuire loro Filter Coarse, verificare se uno degli argomenti proviene da un record Primary o da una copia di cui siano note origine e lunghezza.
2. Ricostruire la creazione degli oggetti di caricamento e la base dei relativi puntatori. Una regola di relocazione o copia deve predire due record di lunghezza diversa e almeno un indirizzo di descrittore su un terzo Program riservato.
