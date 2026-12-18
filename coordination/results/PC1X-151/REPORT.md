# PC1X-151 — Evidenza minima per OS 1.01

**Il Pad Stratificato Alba resta research_only.** La versione da identificare è quella installata sulla PC1X del proprietario, riferita come 1.01. Le fonti verificabili oggi consentono un preflight binario e un profilo strutturale, mentre l'identità della risorsa attiva, la funzione del filtro e i tempi dell'inviluppo richiedono riscontri indipendenti.

## Inventario e provenienza

Ricalcolati SHA-256 e dimensioni di tutti i 142 file .syx in 13 cartelle storiche: 62 digest distinti, inclusi risposte brevi e restore duplicati. 120 file hanno lunghezza 1419/1424 e 22 hanno lunghezza 16/17; la lunghezza non attesta tipo e integrità del frame. L'inventario completo, con percorsi e hash, è local_only. I sei input fissati nel 097 sono presenti e coincidono con i digest attesi; anche il riferimento Piano & Strings del 147 coincide. Il 147 ricostruiva 7/7 frame, quattro digest distinti. Questa verifica attesta identità del contenitore osservato.

| Provenienza | Risultato riutilizzabile | Limite |
|---|---|---|
| PC1X reale, sessioni 11–12 novembre (OS 1.01 riferito dal resoconto, non decodificato dal frame) | 097/144, due A/B isolati di Solar Lead e restore byte-identici. | Cambiamento raw, keymap e filtro semanticamente ignoti; attivazione del layer non osservata. |
| Altri archivi PC1X | Confermati digest delle varianti Amp, resonance, multifield e audible-batch. Il README audible-batch riferisce differenza percepita per otto byte contemporanei; il 097 riferisce differenza al ritorno per Filter Coarse e poco chiara per keymap. | Nessuna registrazione o misura isolata del parametro, stato OS di ciascun file non attestato per hash. |
| Piano & Strings del 147 | Frame reale con checksum e identità, SHA fissato. | OS ignoto, nessuna misura o contrasto di layer. |
| Factory 2.02 e replay | 144/146, profili Solar Lead e Piano & Strings, risoluzione keymap/algoritmo strutturale; 148 copia del tempo Attack1. I due profili sono derivati dallo stesso digest immagine. | Sorgenti comuni, modello di replay, nessuna conferma OS 1.01 o semantica temporale indipendente. |
| PC2 Manager/Orkid | 138, campioni ENVCTRL e FUN; 060 scale di filtro in contesto PC2. | Etichette, unità e ipotesi candidate; compatibilità PC1X non dimostrata. |
| Manuale PC1 Rev. B e resoconti audio | Indicazioni qualitative su famiglie, dinamiche e controller. | Mancano soglie note/velocity per layer, misure numeriche, stato completo nel confronto acustico. |

## Matrice dei sei requisiti PC1X-149

| Ordine | Parte chiudibile offline con gli archivi | Dato ancora necessario |
|---|---|---|
| 1. OS e layer | Pin di hash, geometria e provenienza, 150 STOP. | OS attestato durante sessione e layer eleggibile a nota/velocity fissate. |
| 2. Risorsa e dominio | Directory e record 2.02, due valori keymap raw 1.01 in 144, restore. | Associazione fra record, campione e layer attivo su 1.01; almeno un contrasto indipendente. |
| 3. Filtro/DSP | Gruppi DSP, A/B isolato raw e identità del restore, confronto PC2. | Algoritmo effettivo, direzione/scala/limiti del parametro sullo stesso layer e risorsa. |
| 4. Attack1 | Copia compilatore e tre testimoni 2.02 nel 148, controllo livello adiacente. | Ramo Natural, consumer e due tempi associati a codici distinti su 1.01. |
| 5. Release1 | Copia per Note On 120 e limite 121, corrispondenze PC2. | Riscontro Note Off, consumer, scala e coda misurata sul medesimo layer. |
| 6. Controlli congiunti | Preflight e confronto integrale di un A/B storico e restore, identità 147. | Solo dopo i precedenti, compatibilità musicale e congiunta di una ricetta e prova del ripristino. |

## Protocollo prospettico (massimo tre osservazioni)

Queste sono proposte di evidenza per una futura sessione concordata. Il costo è una stima per il proprietario una volta predisposti strumenti, baseline e condizioni. Un eventuale A/B con modifica è bloccato fino a decisione esplicita e verifica dei prerequisiti; qui non vengono forniti payload né istruzioni di scrittura.

| Osservazione e priorità | Input e stato | Predizione, alternativa e negativo | Dati, STOP e costo |
|---|---|---|---|
| 1. Risorsa/layer, priorità assoluta, read-only | Conferma fotografica OS e Program, acquisire identità di un preset documentato con layer dinamici. Modalità Program, un canale, controller e FX fissi. Nota centrale e più dinamiche, poi note diverse a dinamica costante. | Un'indicazione indipendente del layer eleggibile deve cambiare con la velocity a nota fissa, restare coerente dopo ripetizione ed escludere il solo cambio di ampiezza/campione in un layer invariato. Usare un layer/Program di controllo documentato; invertire nota e velocity come negativo. | Annotare Program, OS, note/velocity effettive, controller, audio solo se autorizzato, riferimento indipendente a layer/campione. STOP se manca quest'ultimo: un contrasto udibile non isola il layer. 3–5 minuti per stato e confronto, la mappa indipendente potrebbe non essere ottenibile dal pannello. |
| 2. Filtro, dopo 1 | Riusare il contrasto storico Solar Lead come ipotesi, stessa risorsa/layer, nota, velocity, amp, effetti e stato invarianti, confronto isolato di due valori documentati. | La variazione di cutoff deve produrre una traslazione riproducibile della regione spettrale attenuata a livello costante. Alternative gain, risonanza o mix di layer. Negativi ripetizione baseline e controllo di un layer non interessato; identità del ritorno. | Registrare stato/OS, hash prima/dopo e restore, diff integrale, note e spettri a livello comparabile. STOP se effetto non discriminante, cambio di altri parametri o restore non verificato. 5–10 min dopo consenso, dominio in unità fisiche resta aperto con due soli valori. |
| 3. Inviluppo, dopo 1 e filtro stabile | Stesso layer, algoritmo, nota, velocity, livelli, stato Natural osservabile; confronto di segmenti Attack1 e Release1 isolati, registrando Note On e Note Off con identici stimoli. | Con Attack1 variato cambia la salita, con Release1 variato cambia la coda dopo Note Off. Alternative livello, inviluppo naturale, effetto/reverb o gain. Negativi stessi codici ripetuti, livello adiacente e altro segmento; attacco e rilascio analizzati separatamente. | Hash e diff delle catture, stato Natural, tracciati audio temporizzati, punti di misura e restore. STOP se stato non controllabile o se non è possibile distinguere segmenti. 10–15 min dopo autorizzazione, servono più punti indipendenti per una formula generale. |

La prima osservazione ha costo minore e precede ogni ipotesi su filtro o inviluppo del layer. Se la PC1X non espone l'identità del layer con i mezzi read-only consentiti, resta un requisito indipendente da soddisfare prima di attribuire i cambiamenti sonori ai campi profondi. Le tre osservazioni condividono la stessa definizione degli stimoli e dei metadati per evitare acquisizioni ridondanti. Non è stato avviato alcun test fisico.

## Adeguamento del brief e controlli locali

Per il brief 149 proporre esclusivamente constraints.os_version da 2.02 a 1.01 con target riportato dall'utente; mantenere structural_only e research_only. Inserire l'OS verificato come evidenza separata quando disponibile, senza rietichettare le fonti factory. I quattro intenti e le sei condizioni restano. Il planner è stato eseguito con il brief adattato e i profili locali fissati.

| Controllo effettivamente eseguito | Esito |
|---|---|
| Profili reali factory 2.02 su target 1.01 | OS unverified, 0 autorizzazioni |
| Copia dello stesso profilo con nome dell'altro Program | Accettazione strutturale, OS unverified, 0 autorizzazioni |
| OS ignoto in un profilo e relativi contesti | OS unverified, 0 autorizzazioni |
| Target 2.02 con due profili 2.02 | matching_declared_profiles_only, 0 autorizzazioni |
| Profili artificialmente rietichettati 1.01, inclusi contesti | matching_declared_profiles_only, 0 autorizzazioni |

Tutti e cinque conservano sei requisiti mancanti. L'accettazione sintattica di un alias o di una dichiarazione OS artificiale non è attestazione di indipendenza; il planner non assegna alcun supporto semantico. L'uguaglianza del digest immagine fra i due veri profili è attesa quando la fonte è il medesimo firmware e va contata come una sola provenienza. Per l'identità binaria si riusa il 147, che verifica il roundtrip senza autorizzare editing. Il verificatore locale conserva inventario, controlli e hash. Nessuna promozione, riattivazione o estensione dell'app.
