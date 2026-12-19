# C-PC1X-077 — Review della consegna OS1.01 PC1X-161

Priorità P0, avviata il 19 dicembre 2026 dal coordinatore tecnico.

## Obiettivo e contesto

Decidere se la consegna `PC1X-161`, sorgente `494dcc0892f1d23d9682bb6df2887cd0558e54c2` e submission `152dd06`, soddisfa il perimetro read-only della scheda: ispezione dell'immagine ufficiale PC1X OS 1.01 fissata nel 153, tre profili factory e pianificazione del brief con due riferimenti. La consegna è già su `main`; la review non promuove parametri e non attesta la versione OS del dispositivo.

Prerequisiti: task PC1X-144/149/151/159/160 accettati, manifest e artefatti locali disponibili, immagine OS 1.01 e provenienza 064 con hash fissati. Input proprietari soltanto `local_only`; nessuna UI, trasmissione, installazione o prova hardware.

## Metodo e controlli

1. Confrontare scheda, diff `5f99d39..152dd06`, report e manifest; verificare artefatti Git con rappresentazione LF e artefatti locali con SHA-256/dimensioni dichiarati.
2. Rieseguire in lettura i tre profili reali, validare v1/v2, ripetere il pianificatore e confrontare gli output conservati. Verificare che le previsioni runtime OS 2.02 restino `unknown` sui profili 1.01.
3. Eseguire controlli negativi su immagine alterata e identità OS/hash rietichettata, oltre alla regressione OS 2.02 pertinente. Non dedurre semantica, dipendenze runtime o acquisizioni indipendenti dalla stessa immagine.
4. Eseguire il gate unico sul HEAD della review. CI non disponibile tramite strumenti locali va distinta dai controlli ripetuti direttamente.

## Accettazione, arresto e deliverable

Accettare soltanto se il diff rispetta lo scope, gli artefatti essenziali sono riproducibili, i controlli negativi pertinenti restano fail-closed e il gate passa. Un difetto concreto comporta richiesta di correzione con test discriminante; un limite già dichiarato non va presentato come verifica hardware. Fermarsi alla decisione su PC1X-161 senza estendere la ricerca o aprire nuovi filoni.

Deliverable: `coordination/reviews/PC1X-161.md`, report e manifest in `coordination/coordinator-results/C-PC1X-077/`, stato motivato in `coordination/queue.json` e chiusura della presente voce. Il manifest registra SHA testato, controlli eseguiti/saltati e artefatti pertinenti.
