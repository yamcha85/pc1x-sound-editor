# C-PC1X-079 — Review del confronto integrale PC1X-163

Priorità P0, avviata il 19 dicembre 2026 dal coordinatore tecnico.

## Obiettivo e contesto

Decidere se `PC1X-163`, sorgente `5e2cb79ef5f25649499e2021fa251b1986d9094a` e submission `cae5ada`, dimostra il confronto statico byte-per-byte dei 128 Program Primary e dei 355 ID famiglia 133 comuni alle immagini ufficiali OS 1.01/2.02 fissate. Dipendenze PC1X-146/153/160 accettate. Nessun replay, disassembly, hardware, export o nuova scansione fuori dai record delimitati.

## Metodo e controlli

1. Verificare scheda, preregistrazione, diff, report, manifest e SHA degli artefatti Git/locali. Rieseguire il verificatore 163 preservando gli input e confrontando gli output conservati.
2. Ripetere in modo indipendente conteggi, identità/offset/lunghezze dei record differenti, esclusivi 2.02 e riferimenti dai Program usando i parser già accettati. Controllare duplicati, scambi, confini e ordine nei casi preregistrati senza pubblicare raw.
3. Verificare esplicitamente che indice 1-based, ID originario `0xA800 + numero` e nome del Program non siano confusi nel riferimento alla risorsa 241. Un'etichetta d'identità errata o ambigua va corretta anche se i conteggi binari sono esatti.
4. Eseguire il gate unico sul HEAD della review; documentazione soltanto, ma distinguere il gate dal controllo sui dati reali e dalla CI.

## Accettazione, arresto e deliverable

Accettare soltanto se conteggi e controlli sono riprodotti e la matrice di trasferibilità non trasforma uguaglianza binaria in equivalenza runtime/audio. Se l'identità del riferimento non è accurata e machine-readable, richiedere la sola correzione di report/manifest/verificatore e una regressione, senza riaprire la ricerca firmware.

Deliverable: `coordination/reviews/PC1X-163.md`, report, manifest e probe in `coordination/coordinator-results/C-PC1X-079/`, decisione motivata in `coordination/queue.json` e chiusura della presente voce con SHA, test e limiti.
