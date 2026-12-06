# C-PC1X-074 — Impronta ENVCTRL nelle immagini PC1 e PC2

**GO strutturale.** L'intera sequenza di 87 valori della funzione getEnvCtrl del blob Orkid fissato da PC1X-138 compare una sola volta come BE16 allineato in PC1 OS 2.02 e una sola volta in PC2 OS 4.00. Le tre codifiche alternative BE32, LE16 e LE32 hanno zero corrispondenze. I controlli che scambiano le voci adiacenti 43 e 44 danno zero corrispondenze in entrambe le immagini.

Ho verificato Git SHA del sorgente e SHA-256 delle due immagini fissate da PC1X-082/086. La fixture verifica rilevamento a offset pari e dispari e riconosce separatamente una tabella con lo scambio. Due esecuzioni riproducono gli stessi conteggi per entrambi i modelli. Lo script riusa la scansione del progetto e produce solo conteggi, con indirizzi e sorgenti originali fuori dal repository.

Questo è un punto d'ingresso concreto per PC1X-140. Si può cercare dal riferimento alla tabella o dal gestore ENVCTRL verso lo stesso indirizzo, fino al primo writer. Il coefficiente mostrato nella GUI PC2 e l'impiego nativo della tabella PC1 restano verifiche distinte. La presenza dei dati lascia aperti lettore, unità audio, OS 1.01 e scrivibilità.

Dalla radice del checkout, con PYTHONPATH impostato alla radice, eseguire `python coordination/coordinator-results/C-PC1X-074/scan_envctrl.py <krznames.cpp> <immagine-PC1> <immagine-PC2>` sui tre file locali già fissati. [Esiti aggregati](summary.json) · [Piano preregistrato](../../coordinator-tasks/C-PC1X-074-envctrl-image-fingerprint.md)
