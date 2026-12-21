# Protocollo operativo PC1X

Riferimento per [AGENTS.md](../AGENTS.md) e [code](DUAL-QUEUE-RULES.md). Non richiede lettura integrale per ogni task.

## Specifica obbligatoria di ogni nuovo task (coordinatore)

Prima di inserire una scheda in coda, verificare che sia autonoma, eseguibile e non duplichi attività o prove già concluse. La scheda deve indicare:

1. Una domanda o un risultato funzionale preciso, motivato rispetto alla missione; separare fatti verificati, ipotesi e incognite.
2. Prerequisiti, dipendenze con stato richiesto, commit o report di partenza, input e strumenti esistenti, contesto OS/modello e disponibilità locale. Non presumere accesso a file, hardware o ambiente.
3. Passi operativi ordinati, perimetro di codice/dati consentito, cosa riutilizzare e cosa non modificare; lasciare libertà implementativa solo dove non cambia la prova.
4. Criteri di accettazione osservabili: evidenze richieste, controlli positivi e negativi pertinenti, confronto con baseline e distinzione fra risultati reali, sintetici e inferiti. Per ogni ipotesi di ricerca specificare una predizione discriminante; un NO-GO motivato è valido senza promuovere campi.
5. Budget circoscritto e criterio di arresto: quando fermarsi, cosa fare se manca un prerequisito e quale singola informazione proporre come prossima verifica. Non aprire filoni generici, ampliare lo scope o creare altri task autonomamente.
6. Deliverable con percorsi, test mirati e comando unico finale, SHA testato, esiti e limiti. Specificare se servono review, nuova autorizzazione o attività utente; non confondere consegna con accettazione o permesso di scrittura.

Il coordinatore verifica la scheda prima di pubblicarla e corregge le ambiguità dei task esistenti prima della loro ripresa. Non prescrivere risultati attesi come fatti, non imporre test ridondanti, non richiedere documenti duplicati. In caso di conflitto o evidenza insufficiente prevalgono i vincoli di sicurezza e il NO-GO. Codex segue la scheda, segnala il requisito preciso non soddisfatto e conserva il lavoro senza improvvisare estensioni.

## Consegna minima
- Riprendere in_progress; altrimenti pending con dipendenze submitted/accepted, salvo requisiti più restrittivi della scheda. Claim con claimed_at_utc.
- REPORT.md: risultato, test realmente eseguiti, limiti o blocco. Per piccoli task bastano poche righe; niente duplicazione del diff.
- manifest.json: artefatti pertinenti e storage (git/local_only); hash e dimensioni quando necessari a riprodurre la prova. Preservare struttura richiesta dai validatori esistenti.
- Aggiornare solo il task pertinente: submitted, oppure blocked con blocking_reason. Il coordinatore decide accepted o correzioni; l'agente unificato può svolgere entrambi i passaggi mantenendo la coda corretta e gli stati previsti.
- Nuove idee Codex in proposals/, pianificazione a cura del coordinatore. Le code JSON sono la fonte degli stati.

### Self-review nel modello a agente unificato
Quando lo stesso agente esegue e coordina un task, può chiuderlo solo dopo aver applicato i criteri e i gate documentati, verificato gli artefatti e registrato la decisione come `self-review` (non indipendente), con SHA, esiti e limiti. Se il task richiede espressamente una review indipendente, oppure le prove/gli strumenti non consentono una decisione affidabile, non auto-accettare: mantenere `submitted` o `blocked` e richiedere un revisore separato. Questo non sostituisce consenso specifico, vincoli di sicurezza o evidenze hardware.

## Date essenziali (entrambe le code)
- `created_at_utc`: creazione del task; `claimed_at_utc`: presa in carico (inizio lavoro).
- `updated_at_utc`: ultimo avanzamento concreto o cambio di stato; non aggiornare per semplice monitoraggio.
- `submitted_at_utc`: consegna Codex; `completed_at_utc`: accettazione Codex o completamento del coordinatore.
- Usare ISO 8601 UTC (es. `2026-11-20T19:30:00Z`), null se non applicabile o ignoto. Non inventare date pregresse; compilare progressivamente al prossimo aggiornamento del task. Conservare le date già note; mantenere `blocking_reason` per i blocchi. Nessun log aggiuntivo obbligatorio.

## Verifiche proporzionate
Gate locale obbligatorio per Codex prima di ogni consegna: `python tools/run_task_checks.py` dopo il commit sorgente; con `--base <SHA-inizio-task>` soltanto un diff non vuoto di Markdown, code JSON e manifest dei risultati usa controlli focused e omette Android; ogni altro diff o dubbio segue il percorso completo. Output breve con scope, PASS/FAIL, tempi, conteggio unittest/skip e NOT RUN espliciti; log per controllo in directory temporanea esterna al checkout, mai committati o copiati integralmente nella chat. In caso di FAIL leggere il solo log pertinente e non ripetere comandi già superati individualmente; dopo modifiche rieseguire il gate. I check richiedono le dipendenze Python e per Android il toolchain/Gradle locale già predisposto; assenze o errori non sono successi. Il gate non sostituisce replay specifici, prove su input locali, test strumentali richiesti o review del coordinatore. Nessun emulatore, installazione, MIDI o hardware automatici. CI resta distinta e non va attestata se indisponibile.

Documentazione: link, coerenza e JSON se toccato. Codice: test pertinenti e regressioni; Android: build APK e test applicabili prima di integrazione, come da missione. Ricerca binaria: baseline normalizzata, hash, diff integrale, contesto, persistenza e rollback; distinguere PC2, PC1X, OS, sintetico e hardware. Non dichiarare prove non eseguite.
Non pubblicare dati proprietari neppure in release private; conservare local_only e metadati non sensibili. Nessun test fisico, installazione o TX senza consenso specifico.

## Git
Sincronizzare prima del lavoro e ricontrollare HEAD prima del push. Commit coerenti, niente force-push/reset distruttivi o sovrascrittura concorrente. Branch/PR se main protetto o modifica Android non verificabile. In caso di conflitto preservare il lavoro e segnalare il blocco.
