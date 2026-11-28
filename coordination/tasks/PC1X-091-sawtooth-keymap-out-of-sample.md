# PC1X-091 — Keymap Sawtooth fuori campione (P0)

Owner PC1X Next. Dipendenze 089/090 accepted. Baseline 64fffa503267b3897893eb03ea5dc62007cb39ed. Obiettivo: verificare se la proiezione congelata in 089 predice gli ID principali del Program GM Sawtooth Wave, indipendente dai tre Primary usati in 089. Valutare separatamente il secondo campo, ancora non generalizzato. Risultato utile alla conversione, non prova dei campioni o della scrivibilità.

## Input
Riutilizzare i manifest 089/090/079, i parser e gli hash già fissati. PC1 2.02 36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725; frame PC2 GM Sawtooth 5b86e49d4fe28dd73a1c9a6c9990283db461278be5bff0263708ed53391fceae; paired2.pc2 3236fe19fa7bf8a0d7d01a4b81decfc1774d97473fbb1b47e77b5e9abd94e483. Candidato compatto -20 / espanso +162 già congelato. Secondo campo -24 / +158: corrispondenza 4/4 sul solo holdout precedente, non ancora generalizzato. Non modificare coordinate dopo il confronto.

## Esperimento
1. Verificare hash e 2/2 gruppi DSP di Sawtooth già ancorati. Predire i due BE16 principali dalla posizione compatta -20 e confrontare con il GM espanso. Confronto separato per -24/+158. Per ciascun campo, riportare match, mismatch, ID distinti e controlli non discriminanti. Il principale ha ID uguale nei due layer secondo 088: inversione non discriminante, non contarla come pass. Usare offset +1, little endian, scambio principale/secondario e Program errato con ID realmente differente. 
2. Per il secondo campo, congelare la medesima ipotesi e verificare sui 7 layer Solar Lead/Classic E Piano già fissati e, separatamente, sulle due catture storiche. Riportare divergenze PC2/PC1X senza spiegarle per ipotesi non dimostrate. Se i dati non sono discriminanti, UNKNOWN. Nessun fitting.
3. Distinguere il confronto GM fuori campione dalla verifica Primary e dalle catture OS1.01. Se 2/2, classificare soltanto la relazione strutturale per quel Program; se fallisce, documentare la portata della contraddizione. Nessun lookup risorse (088), nessuna inferenza su campioni/routing o scrittura.
4. Massimo i riferimenti già fissati; stop al primo prerequisito mancante o a esito completo. Niente nuova scansione globale.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-091, hash, conteggi, controlli per campo e modello, eventuale helper originale minimo. Dettagli proprietari local_only. Nessuna modifica app, registry, allowlist, serializer, export, MIDI o hardware. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
