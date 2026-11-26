# PC1X-070 — Liquid T Lead come benchmark musicale

**Checkpoint prima della sospensione.** Qui sono conservati il replay, la matrice e la bozza verificati sul ramo dedicato. Alla ripresa, riesaminare matrice e priorità contro l’esito di PC1X-069 e la base aggiornata, poi passare alla revisione del coordinatore. Il benchmark resta escluso dall’integrazione corrente.

**Solar Lead 080 è il riferimento PC1X documentato più pertinente tra quelli dell’inventario.** Offre il controllo di filtro passa basso e risonanza, oltre al vibrato da rotella e pressione. Queste funzioni coprono il nucleo del lead. Restano aperti la corrispondenza delle sorgenti, il comportamento dei layer e la fedeltà al timbro PC3. [Inventario PC1X](../../../docs/pc1x-sound-capability-inventory.md)

## Riscontro PC3

La lunghezza dichiarata del contenitore, il blocco a lunghezza firmata e la successione delle lunghezze native delimitano **sei oggetti, inclusi due Program da 3.772 byte ciascuno**. La scansione usa come ancora una breve intestazione iniziale del primo Program. Cerca le componenti fisse dentro entrambi i record senza usare conteggio, passo, marcatori finali o il byte che differisce tra le varianti. Ricava 11 posizioni per Program. La distanza fra posizioni predice il passo di 318 byte e tutti i **22 limiti finali**, poi confrontati con i marcatori. Una firma alterata e la ricerca nei quattro oggetti compagni producono zero corrispondenze. Questo conferma i confini candidati tramite un controllo distinto dalla scansione dei marcatori. [Audit C-PC1X-065](../../coordinator-results/C-PC1X-065/REPORT.md) · [Riepilogo strutturale](geometry.json)

Le etichette sorgente sono sette per variante, nello stesso ordine. Le famiglie testuali indicano un insieme di onde, parziali, due blocchi con etichetta piano e uno con riferimento chitarra. Nove intestazioni condividono una coppia candidata. Le due dei blocchi piano hanno coppie diverse e adiacenti, compatibili con una divisione di qualche intervallo. La coordinata, il ruolo dei campioni e le condizioni di attivazione restano ignoti. Il documento associa la pressione monofonica sia al vibrato sia all’abilitazione dei layer. La variante 2 è descritta come correzione del retrigger sotto sustain. L’audit precedente ha trovato un bit comune alle differenze nei layer e altre modifiche fuori dai blocchi. Il ruolo causale di quel bit resta aperto.

## Mappa musicale e ricetta

Il documento PC3 associa i controlli a passa basso e risonanza, a un secondo stadio denominato Steep Bass, a inviluppo d’attacco, impatto e rilascio, e a chorus, delay e ambiente hall. Descrive per lo slider H il mix del delay e lascia ignoti CC e assegnazione ai layer. Pitch statico, detune, allocazione LFO, curva e livelli di mix restano ignoti. La matrice cita solo ID già presenti nell’atlante e distingue assegnazioni di fabbrica, ipotesi PC2 e riscontri isolati PC1X OS 1.01. Le coordinate strutturali OS 2.02 di Filter Coarse rimangono circoscritte al banco Primary. L’anteprima PC1X-058 è sintetica. [Matrice di compatibilità](compatibility.json) · [Atlante v0.14](../../../schemas/pc1x-layer-field-atlas-v0.14.json) · [Review PC1X-058](../../reviews/PC1X-058-review-2026-11-25.md) · [Audit C-PC1X-064](../../coordinator-results/C-PC1X-064/REPORT.md)

La ricetta concettuale parte da **un nucleo armonico**, con una sorgente sostenuta, filtro modellabile, inviluppo leggibile e vibrato espressivo. Una famiglia a dente di sega è un’ipotesi per il nucleo, in base alla ricorrenza delle etichette PC3. Solar Lead 080 è il riferimento nativo per le funzioni documentate. A quel nucleo si possono aggiungere al massimo tre ruoli:

1. Un rinforzo armonico a basso livello, solo se apporta corpo distinguibile. Un contributo ridondante si elimina prima di ipotizzare un detune.
2. Un rinforzo espressivo via pressione, solo se è dimostrabile un percorso indipendente. In caso contrario la pressione resta assegnata al vibrato del riferimento nativo.
3. Un contributo all’attacco, solo se l’inviluppo del nucleo non copre il transiente e il secondo ruolo porta un miglioramento osservabile. Le etichette piano e chitarra sono indizi per confrontare ruoli, con identità e utilità da stabilire.

Per un minimo riconoscibile si valutano prima sorgente, filtro, inviluppo e vibrato. Le assegnazioni PC3 doppie, il secondo stadio di filtraggio e la catena FX servono a misurare la fedeltà, dopo aver dimostrato le funzioni essenziali. La bozza mantiene ignoti i valori e il layer effettivo, ha `changes` vuoto e viene respinta dal validatore di patch corrente. [Bozza descrittiva](recipe-draft.json) · [Contratto e validatore](../../../docs/pc1x-parameter-contract.md)

## Cinque lacune in ordine di lavoro

| Priorità | Lacuna e effetto musicale | Esperimento discriminante, entro le dipendenze esistenti |
| --- | --- | --- |
| 1 | **Cutoff e risonanza.** La risposta e il picco del filtro definiscono la riconoscibilità. | Per Filter Coarse, ripetere il confronto differenziale del primo consumatore su contesti identici e un Program riservato. Una variazione del coefficiente di frequenza deve essere distinguibile dal guadagno o dal cambio di funzione DSP. Risonanza e Steep Bass restano successivi al primo parametro. [PC1X-068](../../tasks/PC1X-068-note-on-provenance-hardening.md) · [PC1X-069](../../tasks/PC1X-069-first-parameter-evidence-gate.md) |
| 2 | **Sorgente e keymap.** La scelta del campione o dell’onda determina lo spettro prima del filtro. | Se keymap A diventa l’alternativa prevista dalla scheda 069, risolvere l’intera lettura a due byte fino al lookup ROM. Separare lookup invariato, scelta di un oggetto diverso e semplice echo dell’oggetto Program. [PC1X-069](../../tasks/PC1X-069-first-parameter-evidence-gate.md) · [C-PC1X-064](../../coordinator-results/C-PC1X-064/REPORT.md) |
| 3 | **Inviluppo.** Attacco e rilascio separano il corpo sostenuto dal transiente. | Su un percorso futuro di costruzione dell’inviluppo, confrontare l’effetto di EnvCtl e di un singolo segmento con Natural fissato, poi con modalità alternata. Una scala globale deve distinguersi da una durata di segmento. [PC1X-039](../../tasks/PC1X-039-deep-field-coverage-audit.md) · [Handoff inviluppo](../../../docs/pc1x-amplitude-envelope-handoff-2026-11-13.md) |
| 4 | **Pressione, vibrato e gate.** L’espressione può cambiare l’intonazione o la presenza di un layer. | Se il percorso Note On viene consolidato, separare a parità di nota e velocity la propagazione al pitch dalla creazione o dal guadagno della voce. La prova richiede origine distinta, comportamento differenziale e controllo senza pressione. [PC1X-068](../../tasks/PC1X-068-note-on-provenance-hardening.md) · [Handoff modulazione](../../../docs/pc1x-modulation-routing-handoff-2026-11-13.md) |
| 5 | **FX e mix.** Sono importanti per la fedeltà spaziale dopo il nucleo. | Identificare dai dati documentati un percorso PC1X con segnale diretto e ritorno. Una variazione prevista soltanto sul ritorno distinguerebbe il mix dal volume prima degli effetti. [PC1X-033](../../tasks/PC1X-033-sound-engine-capability-inventory.md) |

Per il coordinatore, l’incremento più utile resta il consumo verificabile di Filter Coarse già previsto da 069. L’esperimento fisico comparativo resta nella coda opt-in H-PC1X-004. Il benchmark conclude con un **no-go alla conversione o all’installazione** e **zero campi promossi in scrittura**. [H-PC1X-004](../../hardware-tasks/H-PC1X-004-pc2-pc1x-filter-semantic-comparison.md)

## Riproduzione

L’archivio della fonte autorizzata e i due membri coincidono con gli SHA-256 del coordinatore. Il lettore usa lo stesso buffer per hash e parsing e scrive solo il riepilogo su stdout. Per il PDF è stata usata estrazione testuale locale. Il repo contiene esclusivamente dati aggregati originali, codice e fixture sintetiche. [Manifest](manifest.json)

Due replay hanno prodotto lo stesso riepilogo, con hash dell’archivio invariato. Su Python 3.12.14 sono passati **22 test mirati e 323 test complessivi**, oltre alla compilazione degli strumenti e al controllo dell’allowlist. I test sintetici coprono confini alterati, firme finali discordanti, hash errati, immutabilità dei file e rifiuto della bozza nel validatore di patch. La matrice è verificata contro atlante, proof card e allowlist. Il diff riguarda benchmark, metadati e test.

```sh
python tools/inspect_liquid_t_benchmark.py "$SCRATCH/LiquidT.zip"
python -m unittest tests.test_liquid_t_benchmark tests.test_pc1x_parameter_patch tests.test_coordination_queue tests.test_coordinator_queue -q
python -m unittest discover -s tests -q
python tools/check_pc1x_promotion_matrix.py
```
