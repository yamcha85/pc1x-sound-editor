# C-PC1X-059 — Gap analysis della copertura sonora

Baseline verificata da `android/app/src/main/assets/parameter_catalog.json` e PC1X-047: **56 campi candidati, 9 categorie sorgente, 0 campi scrivibili**. La matrice riclassifica in **13 famiglie funzionali**, senza attribuire alcuna completezza percentuale al motore. Tutti i denominatori delle famiglie restano sconosciuti.

## Copertura candidata per famiglia
Program-common 0; layer topology 0; keymap/stereo 3; algoritmo/DSP 3; filtri 7; envelope 2; LFO 10; modulazione/pitch 9; amp 22; FX 0; controller 0; routing 0; Setup 0. I valori 0 indicano **assenza di candidati nel catalogo binario attuale**, non assenza di funzionalità sullo strumento. I 22 amp includono campi classificati dalla fonte come amplifier: non significano 22 controlli di volume verificati.

## Lacune e criteri di chiusura
- **P0 Program-common e layer:** distinguere intestazione Program, identità slot, numero layer, stato e dipendenze; chiudere solo con identificativi, sorgente, OS e contesto verificabili.
- **P0 algoritmo/DSP:** mappare algoritmo per layer, slot/blocchi e parametri condizionati; la sola osservazione PC2 non basta.
- **P0 keymap/stereo e filtri:** riconciliare report dei byte 453/474 con lettura indipendente, rollback, OS1.01 e semantica audio; non promuovere la scrittura senza consenso specifico.
- **P0 FX/routing:** distinguere effetti globali/Program/layer, send e routing; oggi nessun candidato in queste categorie, denominatore sconosciuto.
- **P1 envelope/LFO/modulazione/amp:** individuare tipi, range, unità, sorgenti e dipendenze per algoritmo; niente scale dedotte da PC2.
- **P1 controller:** separare controlli MIDI documentati da valori di Program modificabili; un CC non dimostra editing del motore.
- **P2 Setup:** inventario separato dai Program, senza contaminare il contratto Program.

## Regole di accesso
Il registro deve conservare anche parametri sconosciuti o solo documentati, sempre read-only. Una categoria con 0 candidati non va nascosta: la UI può mostrarla come *non mappata*. I tag DEVICE_PC1X e l'hash del dump non autorizzano scrittura. Nessun trasferimento hardware in questo lavoro.
