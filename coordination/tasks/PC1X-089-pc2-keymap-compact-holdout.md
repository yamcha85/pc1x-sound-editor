# PC1X-089 — Proiezione keymap compatta PC2 con holdout (P0)

Owner PC1X Next. Dipendenze 084 e 087 accepted. Baseline 323b450d3bb259a8006770dc1aa31e93924583d8. Obiettivo: verificare la singola ipotesi preregistrata in 084, BE16 a -20 dall'inizio del gruppo DSP, usando i nuovi riferimenti 087. Risposta misurabile: numero di predizioni esatte per ciascun layer e controllo negativo. Il successo dà una proiezione strutturale circoscritta, non autorizza scrittura né equivalenza di risorsa.

## Input e preregistrazione
Riutilizzare 084/preregistration.md, 087/manifest.json e gli input locali con hash fissati: PC2 4.00 b09e70edd0eb13636cc3143a9ac3fa5323479285039274daac5abb0e9843b09c, PC1 2.02 36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725, paired2.pc2 3236fe19fa7bf8a0d7d01a4b81decfc1774d97473fbb1b47e77b5e9abd94e483. Confermare le coppie già ancorate senza riscan dei banchi. Solar Lead derivazione (4 layer), Classic E Piano calibrazione (3 layer), Piano & Strings holdout (4 layer). Fissare prima del confronto ipotesi, confini, ordine e criteri di esito; non modificare l'ipotesi dopo aver letto l'holdout.

## Esperimento
1. Verificare hash, geometria e identità delle coppie 087. Estrarre il campo espanso BE16 +162 e il candidato compatto -20 dalla finestra DSP ancorata. Verificare predizione esatta per 7 layer di derivazione/calibrazione; solo se 7/7, aprire il confronto holdout. Richiedere 4/4 holdout, senza fitting. Se mismatch o ambiguità, registrare e stop NO-GO, senza inventare una seconda coordinata.
2. Controlli preregistrati in 084: campo espanso +158 / compatto -24, spostamento di un byte, little-endian, permutazione di layer con ID distinti e Program errato. Distinguere controlli non discriminanti: richiedere almeno un mismatch per alternativa sul campione idoneo; se alternativa indistinguibile, non dichiarare unicità. Riportare conteggi e denominatori per modello.
3. Come confronto separato, applicare la stessa ipotesi congelata ai record PC1 2.02 abbinati in 087 usando sempre la fonte espansa PC2. Non etichettare questo confronto come prova nativa PC1. Se disponibili i due riferimenti storici PC1X di 084, confrontarli separatamente senza contarli come terzo holdout. OS1.01, campioni, routing e consumer restano UNKNOWN. Non generalizzare agli altri Program.
4. Massimo tre Program PC2 già fissati, un'ipotesi e le cinque controprove. Nessuna scansione di risorse o tabella FRQ/PCH. Nessun dato hardware.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-089 con esiti per layer/controllo aggregati, hash, status GO/NO-GO strutturale circoscritto. Dettagli proprietari local_only. Eventuale helper originale minimo e test sintetici solo se necessario. Nessuna modifica app/registry/allowlist/serializer, export, MIDI o hardware. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
