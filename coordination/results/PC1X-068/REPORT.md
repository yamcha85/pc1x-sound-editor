# PC1X-068 — Provenienza della word nel replay Note On su OS 2.02

Il replay verifica che **257 layer di 119 Program Primary** leggono entrambi i byte dalla stessa scrittura del compilatore, inclusi **49 layer riservati**. La prova controlla l’ultimo writer di ciascun byte al momento della lettura. Una riscrittura identica, anche parziale o seguita da ripristino, interrompe la provenienza. Il riscontro riguarda l’uso aritmetico del blocco davanti al DSP. Filter Coarse resta senza lettura ancorata.

| Evidenza | PC1X-066 | PC1X-068 |
| --- | ---: | ---: |
| Layer esaminati | 416 | 416 |
| Compilazioni della word | 386 | 386 |
| Letture nel callback Note On | 257 per cella e valore | 257 con l’ultimo writer verificato per entrambi i byte |
| Letture nel gruppo riservato | 49 | 49 |
| Code di compilazione con sole letture dei tag DSP | 386 | 386 |
| Controlli negativi sui tre testimoni | 12/12 respinti, con criteri generici per due perturbazioni | 12/12 respinti per motivi verificati |
| Letture verificate del candidato Filter Coarse | 0 | 0 |

Il replay di riferimento ha riprodotto byte per byte il dettaglio privato di PC1X-066. I tre file storici di consegna restano ai contenuti originali. Il delta importa dal commit fissato solo il replay, il resolver del layer compilato, la sonda per gli operandi e il loro materiale di verifica. [Consegna PC1X-066](../PC1X-066/REPORT.md) · [Riepilogo aggiornato](summary.json)

## Cosa è stato verificato

- Il compilatore legge due byte da siti, indirizzi e larghezze controllati nel record originale del Program. La sequenza verificata estende il segno di ciascun byte, calcola `100 × primo + secondo` e scrive la word nel flusso compilato. Il replay conserva l’evento di scrittura per ciascun byte attraverso il cambio di fase, le inizializzazioni Note On e il reset del trace. Il callback legge entrambi i byte da quell’evento, estende la word al registro indirizzo e aggiunge 4800. Il replay si ferma dopo l’addizione. La funzione musicale, l’unità e il dominio restano ignoti. [Motore di replay](../../../tools/pc1x_discovery/cpu32_layer_replay.py) · [Audit Note On](../../../tools/pc1x_discovery/pc1x_note_on_consumer.py)
- I valori di registro forniti all’ingresso sono ipotesi esplicite del modello. Gli altri registri e i flag partono ignoti. Il tracciamento conserva i bit noti attraverso copie, stack e operazioni mascherate. Le letture influenti di indirizzi, dati o flag ignoti arrestano il percorso. I riscontri reali hanno richiesto tre dettagli CPU32: la maschera logica azzera i bit che esclude, il test di bit usa solo l’indice modulo la larghezza e la sottrazione long di un registro indirizzo da se stesso produce zero senza definire i flag. Nessuna inizializzazione implicita a zero sostiene le 257 letture.
- Nei tre testimoni, due con lunghezze diverse e uno riservato, spostare le origini attese fallisce al controllo delle due letture del compilatore. Spostare di due byte la radice cambia il fetch osservato e il salto effettivo al target indecodificabile. Il layer disabilitato raggiunge l’esatto ramo di rifiuto. Il callback sostituito viene effettivamente letto dalla cella patchata e il salto raggiunge l’esatto target invalido. Un arresto generico non vale come controllo superato. [Test sintetici](../../../tests/test_pc1x_note_on_consumer.py)
- La CLI convalida la destinazione risolta prima del replay, richiede un file nuovo fuori da Git e rifiuta alias degli ingressi. Gli indirizzi e i trace dettagliati sono conservati all’esterno del checkout.

## Punto di partenza per PC1X-069

`compile_prefix` parte dal gestore nativo del tag layer con il cursore ancorato in ROM, il flusso e il frame in scratch e il dispatch e il directory ricostruiti da PC1X-064/065. Il codice inizializza esplicitamente stack, collegamento alla radice e pochi campi del Program. Due celle sconosciute e 28 voci di directory ambigue impediscono la compilazione dei restanti layer.

`note_replay` parte dal lettore dell’oggetto Program compilato. Le precondizioni sono dispatch e puntatori di avvio ricostruiti, nota al centro dell’intervallo del layer, velocity di prova fissata a `0x4000`, due voci libere, canale zero e controller neutri. Con queste condizioni 117 layer raggiungono il rifiuto, 10 si fermano su memoria scratch priva d’origine e due su istruzioni fuori dal sottoinsieme. Il vincolo vale per questi percorsi e per OS 2.02.

Per un confronto differenziale, `compile_prefix` e `compile_dsp_tail` espongono letture e scritture su un’immagine immutabile, con posizioni del caso fissate prima della prova. `note_replay` espone il trace del consumo. La sostituzione in scratch via `patch_cells` serve da controllo negativo e invalida un eventuale writer sovrapposto. Il wrapper pubblico controlla l’archivio originale. Manca un confronto baseline/variante di un byte ROM che garantisca un’unica differenza nella copia volatile e conservi la provenienza del consumo. È il delta da implementare in 069 se la pista scelta lo richiede.

La coda dei 386 layer supera i tre blocchi DSP leggendo solo i tag. La prima barriera per Filter Coarse è un consumatore raggiungibile che legga il relativo byte di payload. Per la word del blocco `0x40` la prima barriera è il ruolo del valore dopo la somma nel callback, con un’osservazione PC1X indipendente che la distingua da altre interpretazioni. Il replay non estende le conclusioni a OS 1.01 o a PC2. L’allowlist resta a 0 campi scrivibili su 56.

## Riproduzione

Usare il firmware e i due artefatti locali con gli SHA-256 del manifest. I risultati dettagliati restano in una directory esterna a Git. Una seconda esecuzione deve usare un nuovo percorso di output.

Due esecuzioni producono lo stesso riepilogo e lo stesso dettaglio byte per byte. Su Linux con Python 3.11.18 sono passati **75/75 test mirati e 430/430 complessivi**, inclusi i due test che creano symlink. Su Windows con Python 3.12.14 passano 74 mirati e 428 complessivi. Windows ha negato la creazione dei symlink di prova, con uno skip nei mirati e due nella suite completa. Compilazione, validatori delle code, catalogo generato e controllo promozioni passano. [Manifest](manifest.json)

```sh
python -m tools.pc1x_discovery.pc1x_note_on_consumer "$ARCHIVE" "$PROVENANCE" "$MEMORY_MAP" --local-output "$SCRATCH/new-note-on.json"
python -m unittest tests.test_pc1x_note_on_consumer tests.test_pc1x_threaded_parameter_probe \
  tests.test_pc1x_memory_edges tests.test_pc1x_cpu32_audit tests.test_pc1x_cpu32_loader \
  tests.test_pc1x_object_provenance tests.test_coordination_queue tests.test_coordinator_queue -q
python -m unittest discover -s tests
python -m compileall -q tools tests
python tools/generate_android_parameter_catalog.py --check
python tools/check_pc1x_promotion_matrix.py
```
