# PC1X-090 — Riscontro del Program GM Sawtooth Wave in PC1 (P1)

Owner PC1X Next. Dipendenze 064, 079, 088 accepted. Baseline 323b450d3bb259a8006770dc1aa31e93924583d8. Obiettivo: verificare se il Program GM 081 Sawtooth Wave nominato nel manuale PC1 è effettivamente presente nei 521 Program già delimitati di PC1 2.02 e confrontare la sua struttura con il frame GM PC2. È un riscontro di Program, non un lookup per tipo keymap, e non duplica 088. Non dedurre presenza/assenza globale dal solo contenitore.

## Input
PC1 2.02 SHA256 36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725; oggetti delimitati e parser 064; manuale PC1 locale fissato in 088, archivio GM e frame Sawtooth fissati in 079/088; Solar Lead controllo 077. Verificare hash e disponibilità. Il manuale nomina il Program ma non prova che l'ID nativo coincida con il numero visualizzato.

## Esperimento
1. Usare esclusivamente il directory Program delimitato in 064, non ricerca globale di stringhe nell'immagine. Verificare il controllo positivo Solar Lead, fissare una regola di nome/identità prima della ricerca Sawtooth. Contare record omonimi; conservare tipo, confine e contesto banca documentati, senza associare numeri non verificati. Se nessuno o più candidati non disambiguabili, riportare perimetro e stop.
2. Solo per un record univocamente identificato, verificare geometria dei layer e delimitare gruppi DSP con il metodo 064 se applicabile senza modifiche. Confrontare con i due gruppi del frame PC2 GM 079. Distinguere numero layer, ordine e uguaglianza completa; se la geometria GM non è supportata, dichiarare UNKNOWN, non applicare euristiche fuzzy o sviluppare un nuovo parser generale.
3. Controlli negativi: Program diverso, confine spostato e inversione dei layer se distinguibili. Per gruppi identici dichiarare controllo di permutazione non discriminante. Non attribuire keymap, campioni, routing o compatibilità del motore dai soli descrittori; non dedurre OS1.01. Se coincide, classificare soltanto candidato omonimo strutturalmente ancorato.
4. Una sola ricerca nel directory esistente, un candidato e un controllo positivo. Nessun lookup di risorse non ancorate o scansione delle ROM campioni. Esito negativo circoscritto valido. Nessun nuovo download.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-090 con hash, conteggi, controlli, esito e blocco residuo. Dettagli proprietari local_only. Helper originale minimo solo se necessario. Nessuna modifica app, catalogo, allowlist, serializer o piano 079, nessuna generazione/export installabile, MIDI o hardware. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
