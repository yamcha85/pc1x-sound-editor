# PC1X-083 — Ancorare il consumer indiretto della tabella FRQ (P0)

Owner: PC1X Next. Dipendenza: PC1X-082 accepted. Baseline main verificata dal coordinatore: 315652b36a2ec8aa2598734caa61ab2e2e8c32cf. Merge 082: 2a3cfbf265b4494b7a83d5fc1da1fcaeae3fa839; consegna da139c2e5bd8d8e7103dcace5e1aee3864fbc440. Sincronizzare e fissare il proprio SHA-inizio-task.

## Domanda e motivazione

Esiste un percorso di codice verificabile che legge la tabella FRQ tramite base indiretta e usa un indice proveniente da uno specifico byte Depth di un descrittore DSP? La catena campo→indice→lettura signed16→uscita può ridurre il costo di mappatura dei parametri. Separare accesso, provenienza, trasformazione e destinazione; nessuno di questi da solo prova un effetto udibile o scrivibilità.

Fatti accettati: PC1 2.02 e PC2 4.00 contengono una sola corrispondenza completa (255 signed BE16); i precedenti grafi delimitati contengono zero riferimenti diretti decodificati. Le 110/101 coincidenze raw non sono letture. PC2 Manager: 28/28 Depth e 5/5 Coarse, shift negativo 33/33; Solar Lead: 192 byte DSP identici nei quattro contesti. Il consumer e la semantica PC1X OS1.01 sono UNKNOWN.

## Preflight e input

- Leggere REPORT e manifest di coordination/results/PC1X-082; riusare tools/pc1x_discovery/frq_firmware_anchor.py e frq_reference_audit.py, mappe e root già ancorati in 063/064/065/076, coordinate del descrittore da 060/077/081. Non attribuire coordinate da somiglianza.
- Verificare hash delle immagini locali PC1 2.02 (36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725), PC2 4.00 (b09e70edd0eb13636cc3143a9ac3fa5323479285039274daac5abb0e9843b09c), pin sorgenti e grafi dal manifest 082. Riusare gli offset locali; riprodurre una sola volta lo scan iniziale di 082 con il tool esistente per verificare unicità prima di consumarli (non ripetere audit dei riferimenti diretti). Verificare che gli offset siano tradotti in indirizzi dalla mappa specifica, non confondere file offset e VA. Se hash/mappa/offset non coerenti, stop per quel modello, documentare.
- Ghidra e Capstone locali; niente download, hardware o nuove immagini.

## Esperimento ordinato e limitato

1. Preregistrare le classi di riferimenti indiretti e i limiti prima di cercare. Esaminare in ordine: (a) puntatori all'inizio/centro/intervallo della tabella con provenienza da regioni dati e lettori identificabili; (b) indirizzo costruito tramite base + displacement o più istruzioni, includendo LEA/MOVEA e accessi indicizzati; (c) offset relativo a base di segmento o tabella di puntatori. Usare soltanto mappe candidate già documentate e un grafo raggiungibile staticamente già delimitato. Per le coincidenze raw riutilizzare i candidati, filtrare per allineamento, regione, effettivo uso e percorso di codice; non promuovere un valore numerico isolato.
2. Partire da PC1 2.02. Per ogni classe, richiedere un percorso dati riproducibile con valore base, indice, scala, displacement, ampiezza della lettura e istruzione consumer. Per propagazione statica, interrompere su alias, scritture, chiamate o merge di flusso non risolti; registrare UNKNOWN anziché indovinare. Ammessi al massimo 2 candidati complessivi per modello, una routine candidata e il suo chiamante immediato per modello, massimo 2 passate mirate. Nessuna decompilazione/autoanalisi globale. Se emerge un candidato, confrontare struttura e uso nella PC2 4.00 senza assumere equivalenza; altrimenti effettuare solo la stessa ricerca circoscritta su PC2.
3. Per un accesso dimostrato, verificare origine dell'indice: byte Depth ancorato e contesto DSP/algoritmo, eventuale bias/segno/simmetria, output e destinazione (UI/editor, serializzazione o percorso motore; UNKNOWN se non provato). Verificare almeno 3 input distinti disponibili nel ledger 081, inclusi segni opposti e zero se presente, contro la predizione fissata Orkid; nessun fitting. Confrontare con uno shift di codice e un'origine alternativa del byte. Se non è possibile modellare il percorso senza ipotesi irrisolte, non dichiarare relazione al campo.
4. Controlli sintetici mirati per eventuale nuovo helper: riferimento indiretto valido, puntatore raw senza consumer, base/offset errato, lettura fuori range e perdita di provenienza per clobber/merge. Separare risultati sintetici e firmware; un modello sintetico non dimostra l'esecuzione reale.

## Accettazione e arresto

Riportare per PC1/PC2 separatamente: (i) ancora dati verificata; (ii) accesso indiretto verificato oppure UNKNOWN; (iii) origine specifica dal descrittore oppure UNKNOWN; (iv) corrispondenza numerica e destinazione oppure UNKNOWN. Un accesso senza origine è risultato parziale; un NO-GO circoscritto con conteggi e motivi è accettabile. OS1.01 rimane UNKNOWN; nessuna promozione semantica o di scrittura. Fermarsi al primo percorso completo verificabile o dopo il budget sopra; se nessuna evidenza, indicare un solo prossimo esperimento discriminante. Non aprire ulteriori filoni.

## Deliverable

coordination/results/PC1X-083/REPORT.md e manifest.json (SHA input, conteggi, controlli, esito e limiti; evidenze riproducibili locali con hash, storage local_only). Eventuale helper originale minimo e relativi test in tools/pc1x_discovery e tests; dettagli di indirizzi, disassemblato, valori ROM e derivati reversibili solo fuori checkout. Non modificare Android, serializer, atlas, allowlist, firmware, coda coordinatore o coda hardware. Nessun MIDI, TX, flash, installazione, prova fisica. Eseguire i soli test specifici non coperti dal gate e una volta dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; registrare SHA testato, PASS/FAIL/skip e limiti CI. Se il codice non è solo documentazione/coda, non presumere lo skip Android. Consegna submitted, non accepted.
