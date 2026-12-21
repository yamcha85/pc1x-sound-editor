# C-PC1X-091 — Preregistrazione OS 1.01 tag 0x20

## Stato e ipotesi congelati

- Baseline: `7fbbb5e62b50e8cdb9c5a2b42cdf579edbcf6e20`.
- PC1X-140/OS 2.02 delimita un handler del tag 0x20 e le letture candidate dei byte layer-relative +3 e +12.
- PC1X-153/154 offre un precedente metodo di ancoraggio 1.01 per la registrazione 0x21; non si assume che 0x20 sia adiacente o equivalente.
- PC1X-158 non ha ancorato l'entry point 1.01. Ogni risultato rimane statico e non prova l'esecuzione runtime.

## Predizione discriminante

Derivando le firme esclusivamente dal trace OS 2.02 già fissato, le finestre allineate attorno alle due letture del tag 0x20 hanno una singola corrispondenza allineata nell'immagine OS 1.01, la registrazione 0x20 conduce allo stesso target strutturale e le letture conservano i displacement candidati +3/+12. Un match doppio, un target non legato allo slot, un offset alternativo o una finestra fuori budget falsificano la predizione. Non verranno cercate firme sostitutive dopo l'osservazione dell'immagine 1.01.

## Procedura, controlli e stop

Verificare i pin; selezionare e hashare localmente fino a due finestre dal gestore 2.02 prima della scansione 1.01; eseguire una sola ricerca delle firme fissate e della registrazione pertinente. Controllare unicità/allineamento, controlli di offset shiftati e word invertite, corrispondenza del target e massimo 80 istruzioni. Usare il positivo 0x21 di PC1X-153 solo come riferimento metodologico già riportato, senza ripeterne la ricerca. STOP immediato per input mismatch, ambiguità o assenza di radice.

## Perimetro

Input ROM e dettagli restano local-only; in Git soltanto script, hash e conteggi. Nessun replay, hardware, MIDI, audio, semantica, unità, dominio o scrivibilità. Budget una ricerca e un giro di correzione. Gate completo dopo commit perché il delta include Python.
