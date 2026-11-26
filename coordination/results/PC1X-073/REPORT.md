# PC1X-073 — Dal residuo signed alla coordinata in tabella

**GO per la provenienza strutturale. NO-GO per significato sonoro, editing in memoria e trasmissione.** Nei tre Program OS 2.02 già verificati in PC1X-072, la word 0x40 cambia la coordinata dentro la tabella per entrambe le perturbazioni. In ogni confronto resta lo stesso oggetto ROM, lo stesso selettore e la stessa base. Il replay si arresta alla formazione dell’indirizzo. [Riepilogo](summary.json)

| Testimone | Baseline | Primo byte, campione reale dello stesso contesto | Secondo byte, controllo sintetico | Ramo |
| --- | --- | --- | --- | --- |
| Riferimento | Coordinata verificata | Quoziente e coordinata cambiano, oggetto e base stabili | Quoziente e coordinata cambiano, oggetto e base stabili | Fallthrough invariato |
| Scoperta | Coordinata verificata | Quoziente e coordinata cambiano, oggetto e base stabili | Quoziente e coordinata cambiano, oggetto e base stabili | Fallthrough invariato |
| Riservato | Coordinata verificata | Quoziente e coordinata cambiano, oggetto e base stabili | Quoziente e coordinata cambiano, oggetto e base stabili | Fallthrough invariato |

## Uso verificato

Il primo uso del residuo è una divisione signed per una word ROM. Il confronto signed successivo testa il quoziente a 16 bit contro il limite letto nella stessa intestazione. I nove replay superano il controllo e moltiplicano il quoziente per il passo signed della tabella. Il selettore a byte letto dall’oggetto Program in memoria ha un percorso distinto. È raddoppiato e usato per leggere una word ROM di offset relativo alla sua cella. Quell’offset determina la base. L’indirizzo formato è **base + quoziente × passo**. Il codice verifica indice, ampiezza e origine di ogni lettura, il limite del quoziente e l’appartenenza di base e coordinata allo stesso oggetto ROM di famiglia 133 (0x85). Il limite riguarda l’indice della tabella in questi percorsi. Le tre basi corrispondono a tre oggetti distinti fra i tre Program.

Il trasferimento a questo tratto passa solo dal callback di PC1X-072, dopo le verifiche sulla scrittura originale, sulla soglia, sui flag e sul ramo effettivo. I risultati di PC1X-072 coincidono con l’artefatto fissato. Nel tratto aggiuntivo gli eventi di scrittura devono corrispondere a istruzioni precise per D0 e A1. Sostituire D0 con lo stesso numero ma un nuovo writer invalida la prova in 3/3. Un D0 ignoto ferma la divisione in 3/3. Il budget è dieci istruzioni sul solo fallthrough, con arresto se il ramo sul limite è preso. La fixture sintetica controlla separatamente cambio di base da selettore, passo da residuo, limite, dati ignoti, sostituzione dell’origine, divisione per zero e overflow. Nota, velocity e controlli sono fissati all’interno di ogni coppia baseline/variante. Il selettore algoritmo resta candidato. [PC1X-068](../PC1X-068/REPORT.md) · [PC1X-072](../PC1X-072/REPORT.md) · [Strumento](../../../tools/pc1x_discovery/pc1x_table_selection.py)

## Ipotesi e decisione

| Ipotesi | Predizione | Osservazione | Esito |
| --- | --- | --- | --- |
| Coordinata d’intonazione o trasposizione | A risorsa fissa, il parametro muove la coordinata. Una variazione d’intonazione indipendente e misurata dovrebbe associare i passi alla relativa unità. | Coordinata diversa in 6/6 nella stessa risorsa. Manca il confronto indipendente di intonazione e nessuna misura stabilisce cent o semitoni. | **Non discriminata** sul piano musicale. |
| Selettore di risorsa o di regione | Un selettore di risorsa cambia l’oggetto, il selettore o la base. Una regione interna può invece cambiare tramite l’indice. | Oggetto, selettore e base invariati in 6/6. Quoziente e coordinata cambiano. Il contenuto alla coordinata e la sua funzione restano sconosciuti. | **Esclusa** la selezione della risorsa/base in questo tratto. **Non discriminata** la regione interna. |
| Normalizzazione o lookup interno | Il residuo è trasformato, limitato e usato per formare una coordinata in una tabella scelta separatamente. | Divisione signed, controllo del quoziente, passo ROM e base indipendente sono verificati nei nove replay. | **Confermata** la funzione strutturale di formazione dell’indirizzo. Il ruolo musicale rimane aperto. |

Nel verso opposto, il directory di PC1X-064 e la cache documentata dal replay PC1X-066 permettono di risalire alla famiglia 0x85. I metadati disponibili di keymap e il confronto PC2 non associano questa famiglia e la sua geometria a un’unità o a un parametro sonoro PC1X 2.02. Intonazione e selezione di una regione interna potrebbero coesistere. L’esito vale per i tre testimoni e resta distinto da OS 1.01. [Directory PC1X-064](../PC1X-064/REPORT.md) · [Atlante e keymap](../../../docs/pc1x-layer-field-atlas.md)

**Una sola alternativa per il coordinatore.** Cercare negli archivi già disponibili una coppia OS 2.02 dello stesso Program e algoritmo con trasposizione indipendentemente documentata, risorsa invariata e una sola differenza rilevante. Una coppia del genere permetterebbe di verificare la relazione fra passo della coordinata e intervallo dichiarato con un solo confronto offline. Fermarsi se nessuna coppia soddisfa queste condizioni o se varia anche la risorsa. Finché manca un riscontro indipendente, assegnare un nome musicale aggiungerebbe un’ipotesi alla prova strutturale.

~~~sh
python -m tools.pc1x_discovery.pc1x_table_selection "$ARCHIVE" "$PROVENANCE" "$MEMORY_MAP" "$PRIOR_068" "$PRIOR_069" "$PRIOR_072" --local-output "$SCRATCH/new-details.json"
python tools/run_task_checks.py
~~~

I due replay producono dettagli identici byte per byte. Il gate locale passa **12/12**, inclusi test JVM e build dei due APK debug. In Python passano 438 test, con due skip per i symlink su Windows. [Manifest](manifest.json)
