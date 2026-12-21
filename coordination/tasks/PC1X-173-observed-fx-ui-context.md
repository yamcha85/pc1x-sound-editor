# PC1X-173 — Mostrare i punti FX osservati con contesto e limiti

**Esecutore:** PC1X Next · **Priorità:** P0.

## Obiettivo e base

Rendere chiara nell'ispettore Android SysEx esistente la distinzione tra raw del frame e i tre gruppi di punti Program-common FX dichiarati in `evidence/pc1x-program-common-fx-observed.json`: selettore FX-A, Mix Chorus per FX-A 200 e Reverb Time per FX-B 18. Le fonti sono PC1X-157/159/162; i loro report limitano l'osservazione a contesti dichiarati, non attestano OS installato o resa sonora.

Base: fissare l'HEAD corrente prima del claim. Dipendenze accettate: PC1X-157, PC1X-159, PC1X-162 e PC1X-172. Non modificare la UI dell'ispettore rapporti v1–v3 salvo dipendenza indispensabile; il focus è il riquadro di ispezione SysEx già esistente.

## Lavoro delimitato

1. Auditare `ExperimentalFxInspector`, il suo uso nella schermata Android e il decoder/catalogo Python esistenti. Evitare un secondo catalogo indipendente: se Android richiede una rappresentazione statica, aggiungere un controllo automatico di parità con il JSON canonico.
2. Presentare separatamente byte/word raw del frame, offset e riferimento ai punti catalogati. I soli punti etichettabili come **riferimenti osservati** sono FX-A 102/200/335, Mix Chorus 0/50/100 sotto FX-A 200 e Reverb Time 5/14/20/27 sotto FX-B 18.
3. Mostrare origine e contesto dichiarato (Solar Lead, User 001, OS riportato 1.01, sessione/provenienza PC1X pertinente), dipendenze/limiti e una nota esplicita: Program, slot, OS, restore e provenienza del frame attualmente ispezionato non sono autenticati dal decoder. Una corrispondenza raw è un confronto con il catalogo, non prova del valore sonoro corrente.
4. Valori fuori dai punti osservati e campi non coperti dal catalogo restano `raw / UNKNOWN`; nessuna interpolazione, default, nome PC2, dominio generale, scrivibilità o capability. Nessun input utente per dichiarare un frame verificato.
5. Aggiungere test sintetici del decoder/presentazione per i tre gruppi, mismatch di contesto, raw non osservato e conservazione dei limiti nel testo/UI; build APK e gate completo `python tools/run_task_checks.py --base <SHA-inizio-task>`.

## Accettazione e arresto

- L'area è raggiungibile dalla schermata tablet esistente senza creare un secondo inspector o una UI di editing.
- La UI non descrive un punto catalogato come valore verificato del frame se slot, OS e provenienza non sono autenticati.
- Se il JSON non consente una parità affidabile con l'app o i testi restano ambigui, mantenere solo raw e documentare il limite; non ampliare l'evidenza.
- Report, manifest e self-review in `coordination/results/PC1X-173/`; registrare separatamente test JVM, test Compose eseguiti/solo compilati e gate.

Nessuna nuova acquisizione, ricerca, frame reale da modificare, serializer, export, allowlist, MIDI/SysEx outbound, hardware, installazione o test fisico.
