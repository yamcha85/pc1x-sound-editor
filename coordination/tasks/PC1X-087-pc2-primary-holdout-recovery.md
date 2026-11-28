# PC1X-087 — Recupero dei riferimenti Primary espansi (P1)

Owner PC1X Next. Dipendenze 077, 084, 034 accepted. Baseline 0270c6dffa4f95db40414cac05816c334073ab54. Obiettivo: ottenere al massimo due Program Primary PC2 distinti, in rappresentazione espansa nativa e indipendentemente abbinati ai record compatti PC2 4.00, per superare la mancanza di holdout emersa in 084. Non è una nuova scansione delle 142 catture o del GM già esclusi.

## Input e prerequisiti
PC2 Manager 1.1 già usato in 034/060, ambiente Wine isolato con rete none, nessun dispositivo audio/MIDI reale e MIDI simulato. Copie di lavoro dell'archivio Internal PC2 e baseline Solar Lead A1 fissata da 077/084 (SHA256 d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d). Immagine PC2 4.00 SHA256 b09e70edd0eb13636cc3143a9ac3fa5323479285039274daac5abb0e9843b09c. Riutilizzare parser, confini e criteri DSP 077/084. Verificare hash e disponibilità. Se editor/archivio non disponibile o isolamento non verificabile, stop con prerequisito preciso; non installare software né cercare nuove risorse.

## Procedura
1. Preregistrare due Program del banco Primary realmente disponibili nell'archivio nativo, diversi da Solar Lead e fra loro, con gruppi DSP distinguibili e almeno un candidato multilayer con due ID keymap espansi diversi. Selezione basata su nome/struttura, non sui byte della keymap compatta. Un Program è calibrazione e uno holdout; fissarli prima del confronto.
2. Estrarre le rappresentazioni espanse con il parser già verificato oppure, se necessario, aprire e salvare copie locali nell'editor isolato senza modificare parametri. Verificare confini, nome, ordine e uguaglianza esatta dei gruppi DSP con il rispettivo record ROM, ripetibilità e immutabilità dell'originale. Nessuna comunicazione con strumenti reali.
3. Controlli: Solar Lead positivo già fissato; Program errato, permutazione di gruppi distinti e confine spostato devono essere respinti. Non accettare un abbinamento basato sul solo nome. Se due nuovi riferimenti non risultano idonei, consegnare quanto trovato e fermarsi; non ampliare il campione.
4. Registrare se i tre riferimenti PC2 soddisfano i prerequisiti 084 e se gli stessi gruppi corrispondono anche ai record PC1 2.02, distinguendo origine espansa PC2 da PC1X OS1.01. NON provare ancora l'offset keymap sul holdout, preservarlo per verifica successiva. Nessun dato espanso PC2 è una prova PC1X.

## Consegna e arresto
REPORT.md + manifest.json in coordination/results/PC1X-087; hash, conteggi, positivi/negativi e stato di eleggibilità. Input, archivi, estratti, screenshot proprietari e dettagli locali fuori Git. Eventuale helper originale minimo e test sintetici solo se necessario. Massimo due nuovi Program, nessun nuovo download, modifica app/registry/allowlist/serializer, export installabile, MIDI o hardware. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
