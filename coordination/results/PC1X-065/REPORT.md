# PC1X-065 — Mappa di memoria per il tracciamento dei parametri

L’avvio applicativo di OS 2.02 porta al caricatore dei Program e inizializza in **SRAM** sia la tabella usata dal dispatch sia la cella radice del directory. I puntatori ai record originali ricadono in due finestre contigue che lo schema assegna alla **Flash** nella posizione del jumper compatibile con l’immagine. Questo chiude la classificazione ROM/RAM dei puntatori di PC1X-064 e separa il dispatch software dalle finestre degli ASIC audio.

| Fonte e perimetro | Vincolo verificato |
| --- | --- |
| Young Chang, *PC1 Engine Board*, REV A VER 1, 30 giugno 2003, foglio 1. Il diagramma dei cablaggi PC1X, p. 1, identifica la scheda motore. | Il foglio mostra il MC68331, la Flash `AM29F160` U4, la SRAM U3 da 256K×16 e il jumper J2. Due coppie di chip-select arrivano a J2. Un’impostazione collega U4 al ramo `CSBOOT`/`CS0`, l’altra a `CS1`/`CS2`. U3 è sul ramo `CS3`. La posizione fisica del jumper dell’unità rimane sconosciuta. [Schema della scheda, foglio 1](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf#page=1) · [Diagramma PC1X, p. 1](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1_block_diagram_and_cable_connection.pdf#page=1) |
| Motorola MC68331, *User’s Manual* ©1996, §§4.2.1 e 4.8.1, e *Technical Summary* Rev. 2, §§3.5.2–3.5.4, pp. 29–34. | La decodifica considera funzione dei pin, indirizzo base, dimensione, byte lane, spazio CPU e direzione dell’accesso. Il resolver recupera tre sequenze immediate di configurazione. Il puntatore d’ingresso contenuto nel pacchetto raggiunge una delle tre, poi l’inizializzatore della tabella e il selettore ROM correlato in PC1X-064. [Manuale Motorola, pp. 4-51–4-53](https://www.nxp.com/docs/en/data-sheet/MC68331UM.pdf#page=93) · [Technical Summary, pp. 29–34](https://www.nxp.com/docs/en/data-sheet/MC68331TS.pdf#page=29) |
| Firmware OS 2.02 e record delimitati da PC1X-064. | Tutti i **1.760 oggetti** del contenitore, inclusi **521 Program**, rientrano nelle due finestre Flash da 1 MiB. La posizione alternativa di J2 esclude tutti gli indirizzi originali. Anche traslare i record di 2 MiB mantenendo la configurazione compatibile fa fallire tutti i controlli. I due controlli riguardano gli indirizzi usati dall’immagine e lasciano aperto lo stato di altre unità o revisioni. [PC1X-064](../PC1X-064/REPORT.md) · [Riepilogo](summary.json) |
| Inizializzazione CPU32 di OS 2.02, dalle istruzioni che impostano il registro VBR fino all’installazione dei gestori. | Il valore caricato in VBR coincide con la base dei salvataggi iniziali. Le scritture dei due cicli a conteggio fisso determinano `A5`. La finestra SRAM da 512 KiB contiene vettori, celle di dispatch e puntatore radice del directory. Spostarla di 512 KiB esclude sia i vettori sia la tabella. Le locazioni degli oggetti allocati durante l’esecuzione restano da ricostruire. [Resolver](../../../tools/pc1x_discovery/pc1x_memory_edges.py) |
| Young Chang, stessa revisione, foglio 2, con riscontro nel codice OS 2.02. | `CS8` instrada la finestra ASIC da 128 KiB al decoder U9A. `CA15` e `CA16` selezionano i rami MABEL master, MABEL slave e LISA. Il classificatore degli operandi assoluti trova nell’intervallo LISA quattro istruzioni che formano un indirizzo, un sito di lettura word e zero siti di scrittura. Il flusso dai descrittori Program a questi siti rimane aperto. [Schema della scheda, foglio 2](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf#page=2) |

## Confine per Filter Coarse

Le **23 chiamate o salti indiretti** del gestore nativo `0x08` leggono tutti la tabella in SRAM. Ventuno siti usano dieci celle fisse. Nei due siti indicizzati, il byte del cursore Program passa un controllo signed. L’audit segue i successori di `BLE` e verifica che il ramo dei valori rifiutati eviti il caricamento indicizzato fino alla successiva lettura del tag. Se il tag è `0x50`, `0x51` o `0x52`, la cella corrisponde a uno dei tre gestori già ricostruiti e verificati qui nel codice Flash. Quei gestori avanzano il cursore. Restano da dimostrare il tag effettivamente incontrato sui rami indicizzati e la prima lettura del candidato Filter Coarse da un consumatore. L’allowlist rimane invariata. [Riepilogo aggregato](summary.json)

1. Tracciare le letture da `A3` nei rami selezionati dalle dieci celle fisse. Controllare sul corpus riservato se una lettura raggiunge il byte candidato conservando il legame con il record originale.
2. Se il dato passa a un oggetto espanso, seguire la scrittura CPU32 che lo popola fino al successivo accesso in SRAM o alla finestra del motore sonoro. Richiedere origine, larghezza e destinazione verificabili prima di attribuire il campo.

## Riproduzione

Eseguire dalla radice con Python 3.12 e Capstone 5.0.7. Usare il pacchetto OS 2.02 e il JSON locale esatto di PC1X-064 indicato nel manifest. Il comando verifica lo SHA-256 del file di provenienza per intero e ricontrolla identità dell’immagine, conteggi, ordine e limiti dei record. Gli indirizzi restano nel file locale indicato. Due esecuzioni riproducono la stessa evidenza e lo stesso riepilogo. [Manifest](manifest.json)

```sh
python -m tools.pc1x_discovery.pc1x_memory_edges /local/PC1X_COMB202.zip /local/object-provenance-final.json --local-output /local/new-memory-edges.json
python -m unittest tests.test_pc1x_memory_edges tests.test_pc1x_cpu32_audit tests.test_pc1x_cpu32_loader tests.test_pc1x_object_provenance tests.test_coordination_queue tests.test_coordinator_queue -q
python -m unittest discover -s tests -q
```

Sono passati **50/50 test mirati** e **392/392 nella suite completa**. I nove test del resolver includono elenchi di oggetti vuoti, troncati o alterati, geometria fuori limite, `BLE` con destinazione errata e `LEA` come controllo per la formazione di indirizzi. La verifica include il correttivo dei validatori di PC1X-056 per le dipendenze tra code. [Test del resolver](../../../tests/test_pc1x_memory_edges.py)
