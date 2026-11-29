# PC1X-117 — Descrittori delimitati, campo differente non consumato

**Esito: NO-GO per routing.** I due puntatori del lookup 116 identificano due record contigui, delimitati dallo scanner dei chunk nella stessa regione a firma verificata e indicizzati nella directory della famiglia `0x66`. I record hanno lunghezze rispettivamente 38 e 40 byte; il controllo di tipo `4` si trova a offset 12 e 14. Sono entrambi seguiti da 24 byte entro i rispettivi confini. La differenza di dimensione è nella parte precedente il controllo; non attribuire un nome musicale ai record.

Confrontando i 24 byte allineati dopo il controllo di tipo, i primi sei sono uguali e **due byte successivi differiscono**. Questa è una differenza reale fra i due record ancorati, non dimostra che quei byte siano una mappa di routing.

Nel percorso compilatore riprodotto, la word di displacement letta dai record vale 8 o 10; viene usata come offset relativo per raggiungere il controllo di tipo. In tre testimoni, inclusa la partizione riservata, la variante sintetica 2→1 cambia displacement e indirizzo raggiunto in 3/3; il controllo adiacente lascia invariato il percorso del lookup in 3/3. Nei primi **21 passi**, dal caricamento del displacement fino al primo ritorno dalla routine, vengono letti il displacement, il tipo e i primi sei byte dopo il tipo, ma **nessuno dei due byte diversi**. La struttura discriminante non è dunque collegata a un consumo DSP: il fatto che un indirizzo cambi non è un cambiamento dimostrato della configurazione sonora. I due byte diversi sono fuori dal tratto iniziale copiato.

Il confronto vale per il replay e per le precondizioni ricostruite, non prova assenza di altri lettori o equivalenza audio. I trace locali contengono anche passi successivi acquisiti durante il riuso del replay precedente; la conclusione qui usa solo la finestra di 21 passi fino al primo ritorno, entro il limite di 60 e senza proseguire in altri chiamanti. Il cambio isolato del selettore non costituisce un Program valido, né un risultato PC2 trasferibile a PC1X OS 1.01. Nessuna modifica alla allowlist, hardware o firmware.

## Controlli e prossima prova

L'audit 116 è stato rieseguito con hash verificati; scanner e directory ancorano entrambi i puntatori a un solo record e il controllo del tipo rimane dentro ciascun confine. Il confronto allinea i payload rispetto al controllo effettivo, non all'inizio dei record di lunghezza diversa. Il verificatore locale controlla i tre testimoni, le tre varianti, la prima istruzione, il primo ritorno, il displacement letto e l'assenza di letture dei due byte differenti nella finestra tracciata. Non è stato ricostruito un consumer per quei byte.

La prossima informazione discriminante è un **chiamante o percorso nativo, ancorato indipendentemente, che legga uno dei due byte differenti**; soltanto dopo si potrà verificarne la destinazione e una relazione con i blocchi DSP. Nessuna scansione cieca di firmware è necessaria per interpretare questo esito.

[Preregistrazione](preregistration.md) · [PC1X-116](../PC1X-116/REPORT.md) · [Manifest](manifest.json)
