# PC1X-136 — Radici candidate per lo scheduling delle modulazioni

**Esito:** le fonti hardware rendono formulabile un test mirato su una catena PIT e una su GPT. Il produttore e il primo ripristino del descrittore A3 hanno precedenza nel quadro attuale. La radice nativa, la cadenza e il luogo di aggiornamento di LFO, FUN e inviluppi su PC1X restano aperti. Il GO riguarda la verifica mirata della provenienza, condizionata alla presenza dei discriminanti indicati.

Base `77225d38f6ee17d66ffe81bb757e7bee6db0c5d4`. Criteri fissati in [preregistration.md](preregistration.md). La [tabella delle predizioni](summary.md) indica osservazioni necessarie e controprove.

## Dove si ferma la prova del firmware

PC1X-128 ancora tre celle compilate. PC1X-129/130 osservano le copie nel record voce a +302, +314 e +316. PC1X-131 delimita tre record della famiglia Shape 0x72, con terminazioni che leggono via A3 postincrementato e saltano al puntatore prelevato. Queste osservazioni danno il layout e l'ordine del consumo locale. Per risalire al servizio chiamante servono ancora il produttore effettivo del descrittore e una sua selezione o ripresa osservata a partire da una radice nativa.

Il manuale Gforth mostra un interprete con puntatori al codice e argomenti inline. Documenta anche che esecuzione diretta e indiretta possono usare percorsi differenti. È un confronto per identificare un possibile confine tra salvataggio, ripristino e dispatch. Le istruzioni osservate a valle di A3 consentono più architetture e lasciano aperta l'identità di un eventuale interprete. [Gforth 1.0, Threaded code](https://gforth.org/manual/1.0/Threaded-code.html)

## Una catena verificabile per ogni sorgente CPU

Il manuale MC68331 specifica il PIT nel SIM. PITR deve avere PITM diverso da zero, PICR deve avere PIRQL diverso da zero e PIV seleziona il vettore. Un test di provenienza deve risolvere la scrittura che abilita l'interrupt, il relativo vettore usando il VBR effettivo, poi il passaggio dal gestore al descrittore. Questo restringe la ricerca rispetto a ripetere il bootstrap o a iniziare da A3 già preparato. La definizione della periferica offre un test di esclusione se il timer è disabilitato o il vettore porta a un servizio estraneo. Il tutorial Motorola propone separatamente un esempio GPT con compare, cancellazione del pending e ritorno dall'eccezione. Esclude la TPU dal MC68331. Nessuna di queste fonti mostra le scritture o l'uso del gestore su PC1X. [NXP MC68331, §3.2.7](https://www.nxp.com/docs/en/data-sheet/MC68331TS.pdf#page=21) · [Tutorial Motorola, §§4.5.2–4.6](https://www.nxp.com/docs/en/application-note/M68331_332TUT.pdf#page=42)

Nel brevetto Rodgers US5262581A il servizio ai generatori avviene a intervalli, mentre l'avanzamento del campione appartiene alla generazione del tono. Il manuale PC2 colloca il MIDI clock tra le impostazioni globali di sincronizzazione, che interessano anche l'arpeggiatore. Nel quadro PC1X restano quindi cinque grandezze da dimostrare separatamente: frequenza di campionamento, intervallo di aggiornamento dei controlli, periodo di interrupt, ordine di servizio delle voci e sincronizzazione MIDI. Nessuna frequenza è assegnata al PC1X con queste fonti. [Rodgers US5262581A, descrizione](https://patents.google.com/patent/US5262581A/en) · [Manuale PC2, cap. 5, Clock (Global)](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf#page=111)

La ricerca si è svolta su fonti esterne e sui risultati già pubblicati nel repository. Le predizioni sono prospettiche.
