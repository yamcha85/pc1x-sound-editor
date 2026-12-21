# C-PC1X-087 — Supporto per codice e relazione DSP1/DSP2 entro l'algoritmo

## Obiettivo e contesto

C-PC1X-086 ha mostrato che i codici DSP1 sono quasi partizionati per algoritmo e che DSP2 è condiviso. Questo task **raffina il dominio candidato**: per ciascun algoritmo fornisce il supporto per singolo codice DSP1/DSP2 (in quanti layer compare), distingue codici ben supportati da occorrenze isolate, e verifica se **entro lo stesso algoritmo** i due selettori DSP1 e DSP2 sono legati. Offline e riproducibile sui 416 layer factory OS 1.01. Nessuna semantica o scrivibilità.

Base `4a08c897cba8248dcf1221a9bd57ef458e50d882`. Dipende da C-PC1X-084/085/086. Riusa i parser e i pin esistenti.

## Ipotesi e predizioni discriminanti

- H1 (supporto distribuito): alcuni codici DSP1/DSP2 compaiono in molti layer e altri una sola volta. Predizione: distribuzione di supporto con code ben supportati e code isolati; un codice isolato è un'osservazione debole, non un dominio.
- H2 (indipendenza entro l'algoritmo): dati l'algoritmo, DSP1 e DSP2 sono indipendenti. Predizione: purezza `DSP1→DSP2` e `DSP2→DSP1` entro l'algoritmo vicina alla purezza di base (nessuna dipendenza aggiuntiva). Se una direzione è molto alta, i due selettori sono legati anche a parità di algoritmo.

## Metodo

1. Fissare e verificare gli input come C-PC1X-084/085/086. Fallire su hash o struttura non corrispondenti.
2. Estrarre i 416 layer con gli stessi strumenti. Per ogni algoritmo (1, 2, 4): elenco dei codici DSP1 con conteggio layer, elenco DSP2 con conteggio, numero di codici con supporto ≥ 5 e con supporto ≤ 2.
3. Entro ciascun algoritmo con abbastanza layer (1 e 2): purezza condizionata `DSP1→DSP2` e `DSP2→DSP1` con supporto minimo; confrontarla con la purezza non condizionata per stabilire se l'algoritmo spiega la relazione.
4. Ripetere l'estrazione due volte per determinismo.
5. Output pubblico aggregato: conteggi per codice, flag di supporto, purezze entro algoritmo. Nessun valore raw proprietario oltre i codici numerici già pubblicati.

## Arresto e deliverable

- STOP motivato se un input manca o un record non è analizzabile.
- Deliverable: `domain_support_audit.py` riproducibile, `REPORT.md` e `manifest.json` in `coordination/coordinator-results/C-PC1X-087/`. Output dettagliato `local_only`; in Git solo aggregati, conteggi e hash.
- Nessuna semantica, causalità, unità o scrivibilità; nessuna promozione allowlist. Nessun hardware, MIDI, audio, emulatore o installazione. Un NO-GO è un esito valido.
