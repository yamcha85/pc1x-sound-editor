# PC1X-113 — Consumo del puntatore corretto dalla risorsa (P0)

Owner PC1X Next. Dipendenze 108/109/111 accepted. Baseline piano deb6b93ab84272416b5f33c978f2f4eedbd0da60; fissare HEAD effettivo. Domanda: a cosa serve il puntatore A0 corretto con il byte signed della risorsa? 111 dimostra la somma in 9/9 replay, non la selezione campione. Non ripetere la verifica del primo consumo.

1. Verificare hash e disponibilità delle tre baseline e perturbazioni 111. Ripartire esattamente dopo la somma ad A0, conservando identità del writer e mappa di memoria 065. Preregistrare prima della continuazione: la differenza di puntatore dovrebbe propagarsi alla prossima lettura relativa ad A0 oppure essere annullata da una nuova assegnazione; distinguere indirizzo, dato e nuovo writer.
2. Seguire una sola catena fino al primo accesso effettivo attraverso il puntatore derivato o alla sua sovrascrittura, massimo 40 istruzioni e un chiamante per testimone. Verificare regione, confine dell'oggetto, larghezza, provenienza; se si forma un lookup distinto, verificare tipo e ID con directory 064. Se il puntatore esce dal record, non presumere validità: richiedere mappa/oggetto destinatario ancorati. Stop su salto opaco o origine ignota. Nessuna ricerca cieca.
3. Controllare le sei perturbazioni precedenti e baseline, incluso il testimone con incremento invariato. Predizione sullo spostamento della prossima lettura se conserva provenienza; confronto writer sostituito e offset errato. Distinguere accesso al dato, identità nominale della risorsa e ruolo musicale. Se il modello non arriva a una lettura, documentare la precisa istruzione/condizione bloccante (solo dettagli local_only). Non attribuire campione senza evidenza.
4. Massimo tre testimoni, una catena, nessuna nuova acquisizione, firmware modificato o payload reale; no hardware, TX, Android, serializer o promozione allowlist. OS1.01 distinto.

## Consegna
REPORT.md + manifest.json e preregistration.md in coordination/results/PC1X-113. Esiti e singolo blocco; dettagli grezzi local_only. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
