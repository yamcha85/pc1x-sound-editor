# C-PC1X-086 — Dominio condizionato di DSP1/DSP2 per algoritmo e direzione della dipendenza

## Obiettivo e contesto

C-PC1X-085 ha trovato una sola dipendenza forte: `dsp1_function_selector_candidate → structure.dsp_algorithm_selector` (purezza 0,9928). Questo task chiarisce la **forma** di quella dipendenza: se i codici DSP1 (e DSP2) sono **partizionati per algoritmo** (ogni codice appartiene a un solo algoritmo) oppure condivisi, e qual è la direzione (l'algoritmo determina DSP1 o viceversa). Offline e riproducibile, sui 416 layer factory OS 1.01. Nessuna semantica o scrivibilità.

Base `7ec299297bbd729506ee2d789b13097219d7b073`. Dipende da C-PC1X-084/085 (stessa estrazione). Riusa i parser e i pin esistenti.

## Ipotesi e predizioni discriminanti

- H1 (partizione): ogni valore DSP1 co-occurs con un solo algoritmo. Predizione: purezza `DSP1→algoritmo` vicina a 1 e insieme dei valori DSP1 condivisi piccolo o vuoto; il dominio DSP1 per algoritmo è disgiunto dagli altri.
- H2 (condivisione): almeno alcuni codici DSP1 appaiono sotto più algoritmi. Predizione: insieme condiviso non vuoto.
- Direzione: `algoritmo→DSP1` ha purezza bassa (un algoritmo ha molti codici DSP1) mentre `DSP1→algoritmo` è alta. Se entrambe sono alte la relazione è quasi biunivoca.

## Metodo

1. Fissare e verificare gli input come C-PC1X-084/085 (immagine `PC1X-153/firmware.bin` SHA `be39b32e…b7630`, provenance `PC1X-064/object-provenance-final.json` SHA `58ef70d7…8a318`). Fallire su hash o struttura non corrispondenti.
2. Estrarre i 416 layer e i campi con gli stessi strumenti (18 field ID). Considerare i layer in cui sono presenti `structure.dsp_algorithm_selector` e `dsp1_function_selector_candidate` (e DSP2).
3. Per ogni valore di algoritmo: dominio DSP1 (valori distinti con conteggio) e dominio DSP2; conteggio layer. Calcolare l'insieme dei valori DSP1 condivisi fra algoritmi e, per ognuno, gli algoritmi che lo contengono.
4. Direzione: purezza condizionata `DSP1→algoritmo` e `algoritmo→DSP1`, con supporto minimo e valori distinti per lato; ripetere l'estrazione due volte per determinismo.
5. Output pubblico aggregato: domini per algoritmo, valori condivisi, purezze e supporti. Nessun valore raw proprietario oltre i codici numerici dei selettori già pubblicati.

## Arresto e deliverable

- STOP motivato se un input manca o un record non è analizzabile.
- Deliverable: `conditional_domain_audit.py` riproducibile, `REPORT.md` e `manifest.json` in `coordination/coordinator-results/C-PC1X-086/`. Output dettagliato `local_only`; in Git solo aggregati, conteggi e hash.
- Nessuna semantica, causalità, unità o scrivibilità; nessuna promozione allowlist. Nessun hardware, MIDI, audio, emulatore o installazione. Un NO-GO (nessuna struttura condizionata) è un esito valido.
