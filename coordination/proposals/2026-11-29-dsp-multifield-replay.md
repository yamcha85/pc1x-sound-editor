# Proposta: effetto congiunto della transizione algoritmo PC2 nel replay PC1

**Stato:** proposta per il coordinatore; non è una scheda in coda né un'autorizzazione alla scrittura. Non duplicare [PC1X-117](../tasks/PC1X-117-selected-algorithm-descriptor-routing.md), che indaga i descrittori selezionati e il loro primo consumo. Da considerare solo dopo la sua consegna e dopo la valutazione del [confronto indipendente](../../docs/pc1x-116-compiled-stream-followup.md).

## Domanda e motivazione

Nel confronto PC2 Manager Solar Lead Algorithm 1→2 sono cambiati insieme il selettore espanso +180 e i byte +183 e +227. Nel replay PC1 OS 2.02, cambiando il solo selettore 2→1 su tre testimoni, i 350 byte scritti nel flusso compilato sono rimasti uguali; il controllo adiacente ha invece cambiato due byte. Si propone di verificare se la combinazione di cambi osservata in PC2 sia distinguibile dal singolo cambio nel modello PC1. L'uguaglianza delle uscite nel modello non prova equivalenza sonora né validità di un Program.

## Prerequisiti e perimetro

- PC1X-117 consegnato e valutato; verificare che una sua prova non risponda già alla domanda. Fissare l'HEAD e i risultati rilevanti prima del claim.
- A1 e Algorithm 2 PC2, con hash e diff integrale già registrati in [PC1X-009](../results/PC1X-009/REPORT.md). La variante Algorithm 3 non serve. Verificare localmente anche firmware OS 2.02 e i gruppi DSP del testimone corrispondente; se Program, layer, record o corrispondenze non sono ancorabili individualmente, STOP.
- Congelare prima del confronto la proiezione di **tutti e tre** i byte nei record compatti delimitati, motivando la geometria con 064/087/089/116. Non attribuire a +227 un significato universale. Non proiettare per somiglianza dei soli nomi. Controllare baseline ed eventuali effetti dipendenti prima di applicare varianti.
- Un solo testimone Solar Lead ancorato, un percorso compilatore già verificato, copie esclusivamente in memoria e nessuna ricetta esportabile. Il confronto è **sintetico**, non un Program PC1X reale convalidato.

## Esperimento discriminante

Preregistrare gli indirizzi locali, i valori di partenza e le varianti esatte: baseline, ogni singola sostituzione che altera uno solo dei tre campi, sostituzione congiunta dei tre campi e una ripetizione identica del baseline. Usare solo valori effettivamente osservati nell'A/B PC2, dopo avere dimostrato che sono applicabili come esperimento al record PC1 ancorato; non affermare che producano un Program valido. Prevedere un controllo positivo sul byte adiacente già documentato, specificando che esso modifica il flusso e **non** è un controllo neutro complessivo.

Registrare origine, letture, writer e diff completo delle posizioni scritte e dei bit noti nel flusso compilato. Predizione di modello da verificare: se il ramo noto continua a saltare i payload DSP, i cambi +183/+227 potrebbero non produrre differenze nel flusso; un effetto dei campi congiunti, assente nei singoli, sarebbe un'interazione osservata **solo nel modello**. Confrontare invece anche risultati parziali e arresti: lettura non raggiunta o stato ignoto non sono prova di irrilevanza sonora. Una differenza del flusso non dimostra routing o comportamento audio.

Budget: le varianti fissate, un testimone e il percorso già ricostruito; nessuna scansione generica o ricostruzione aggiuntiva. Se il modello non raggiunge una lettura pertinente, fermarsi e indicare una sola precondizione discriminante per la prosecuzione. Nessun firmware modificato, dispositivo, MIDI, serializer, Android o promozione allowlist.

## Consegna suggerita

Report e manifest con commit testato, hash degli input, comandi, controlli ed esito GO/NO-GO limitato. Tracce, indirizzi, firmware e dump restano `local_only`; nessun trasferimento su hardware. Il coordinatore decide se inserire la proposta in coda e con quale priorità.
