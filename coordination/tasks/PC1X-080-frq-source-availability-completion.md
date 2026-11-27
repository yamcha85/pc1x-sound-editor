# PC1X-080 — Completare il solo confronto FRQ rimasto aperto (P1)

Owner PC1X Next. Dipendenza: PC1X-078 accepted. **Non blocca né interrompe 079, che ha priorità P0.** Obiettivo unico: completare i 28 confronti rimasti UNKNOWN per indisponibilità locale del sorgente Orkid, senza ripetere geometria o esperimenti.

## Prerequisito verificato dal coordinatore
Il coordinatore ha riaperto il file esatto attraverso il connettore GitHub e riscontrato il blob SHA:
- https://github.com/tweakoz/orkid/blob/a8490457e7adaa45a7b7dc976ef63d8abde909f7/ork.lev2/src/aud/singularity/krz/import/krznames.cpp — dd3eceb8908f88224c0490e0f500c9a8cde14ca3.
- https://github.com/tweakoz/orkid/blob/a8490457e7adaa45a7b7dc976ef63d8abde909f7/ork.lev2/src/aud/singularity/krz/import/krzio_fparam.cpp — dc32516d7d9149960e77e7700f58c371d071d084 (pin precedente C-PC1X-067).

Usare questi due file soltanto, mediante accesso pubblico consentito (GitHub connector fetch_file con repository/ref/path se disponibile, oppure download Raw dalla pagina fissata o git show da copia locale verificata). Controllare i Git blob SHA, non confonderli con SHA-256. Il coordinatore ha verificato l'accessibilità del primo file tramite proprio connettore, **non** l'accesso dal runtime Codex. Se la normale acquisizione non è possibile o l'hash non coincide, registrare il blocco specifico e fermarsi; niente tentativi di aggiramento, installazioni, clone integrale o ricerca di versioni sostitutive.

## Verifica
Riutilizzare il ledger locale 060 con SHA-256 e verifica riportati in 078, e le cinque coppie Coarse già fissate. Applicare le conversioni FRQ del sorgente fissato ai dati e alle etichette già osservati, senza rifit e senza nuovi esperimenti. Contare match, mismatch, UNKNOWN separati per contesto e almeno un controllo negativo code-shift. Se un contesto non è confrontabile, esplicitare la ragione. Non riprodurre le tabelle o il codice esterno nel repository; solo conteggi, riferimenti, hash e conclusioni originali. Se serve un piccolo script originale, tenerlo parametrico rispetto ai sorgenti locali; nessuna tabella incorporata. Nessun replay geometrico, DSP mapping generalizzato, nuova acquisizione, modifica allowlist/Android/serializer o test fisico. Nessuna deduzione di scrivibilità PC1X da concordanza PC2.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-080. Fonte verificata o motivo concreto di mancato accesso, confronto dei soli 28 punti e cinque Coarse, esito negativo valido, limite residuo, controlli specifici e gate finale unico `python tools/run_task_checks.py --base <SHA-inizio-task>`. Stop. Non creare altri task.
