# C-PC1X-083 — Ridurre tempi e scritture del gate

## Obiettivo e misura iniziale

Su richiesta del proprietario, ridurre costi di sviluppo senza modificare missione, ruoli, prove su dispositivo o criteri di accettazione. C-PC1X-082 ha già ridotto le letture delle code: non duplicarlo e non cambiare modelli, billing o configurazione globale.

Dai log reali su `235d729`: Android 87,1 s, suite Python 16,9 s; un gate solo documentale ha comunque eseguito 17,8 s di Python. PC1X-163 ha compilato Android anche perché il diff includeva soltanto il manifest. Il test `test_parameter_discovery_inventory` riscrive due artefatti storici PC1X-047 a ogni esecuzione. Non esiste una build cache Gradle condivisa.

## Lavoro consentito

1. Rendere il gate consapevole del diff con `--base`: per sole modifiche Markdown, tre code JSON e `manifest.json` sotto `coordination/results/` o `coordination/coordinator-results/`, eseguire controlli focused su JSON/code e non Android. Ogni altro file, path vuoto, base invalida o errore Git deve conservare il percorso completo e fail-safe. L'output deve dichiarare esplicitamente controlli NON RUN, senza presentarli come full suite.
2. Aggiungere test sintetici per classificazione e piano: manifest inclusi; codice, schemi, fixture, script dei risultati e altri JSON devono sempre richiedere il percorso completo. Aggiornare istruzioni/skill senza duplicare regole.
3. Parametrizzare l'output del builder PC1X-047 e far scrivere i test in una directory temporanea esterna al checkout; gli artefatti Git non devono cambiare.
4. Attivare la build cache Gradle locale del progetto e misurarla con una seconda build sullo stesso SHA, possibilmente da un worktree distinto. Registrare tempi e limiti senza promettere percentuali generali. Nessuna rimozione di `--offline`, test o target Android.
5. Nella guida del coordinatore chiarire quando riusare un gate completo verificato sullo stesso SHA e albero, distinguendo CI/log accessibili da un semplice risultato riferito. Le probe specifiche e la review restano obbligatorie.

## Accettazione e arresto

- Test mirati e gate completo passano sul commit sorgente, inclusi JVM/APK/AndroidTest; nessun comportamento applicativo o semantica dei parametri cambia.
- Un caso reale metadata-only mostra i controlli focused e Android NON RUN; un caso misto o di codice conserva tutti i controlli. Il gate completo lascia il checkout senza le modifiche PC1X-047 generate.
- Misurare la cache con comandi e SHA, senza dichiarare risparmi monetari o token non misurati. Se la cache non aiuta o introduce problemi, rimuoverla e conservare soltanto le ottimizzazioni sicure.
- Fermarsi a questi interventi. Nessuna nuova ricerca PC1X, modifica MIDI/allowlist/UI, hardware, installazione o apertura di altri task.

Deliverable in `coordination/coordinator-results/C-PC1X-083/`: report breve e manifest con SHA, comandi, esiti, tempi, skip e limiti. Stato del solo C-PC1X-083 secondo il ruolo coordinatore; nessuna accettazione di task PC1X Next.
