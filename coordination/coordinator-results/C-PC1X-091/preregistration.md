# C-PC1X-091 — Preregistrazione OS 1.01 tag 0x20

## Stato e ipotesi congelati

- Baseline: `7fbbb5e62b50e8cdb9c5a2b42cdf579edbcf6e20`.
- PC1X-140/OS 2.02 delimita un handler del tag 0x20 e le letture candidate dei byte layer-relative +3 e +12.
- PC1X-153/154 offre un precedente metodo di ancoraggio 1.01 per la registrazione 0x21; non si assume che 0x20 sia adiacente o equivalente.
- PC1X-158 non ha ancorato l'entry point 1.01. Ogni risultato rimane statico e non prova l'esecuzione runtime.
- Input OS 1.01/2.02 e provenance sono quelli hash-pinned in `PC1X-153`, `PC1X-063` e `PC1X-064`; il loader 2.02 riusa l'archivio PC1X-061 fissato nel task.

## Predizione discriminante

Le firme sono congelate dal trace OS 2.02 PC1X-140 e dal binding PC1X-064 prima di cercare nell'immagine OS 1.01: due finestre da 48 byte/15 istruzioni, avviate alle letture `move.b (a3)+, d0` per gli offset del tag +3 e +12 ricavati dalla progressione del cursore; una finestra da 16 byte/5 istruzioni avviata alla scrittura che registra il tag 0x20. I byte di entrambe le letture e della registrazione hanno una singola corrispondenza allineata in OS 1.01; le tre corrispondenze condividono lo stesso spostamento fra immagini e i controlli di shift +2 e word invertite falliscono. La root OS 1.01 inferita da questo spostamento, seguita con un solo trace CPU32 limitato a 256 byte, ripete la progressione del cursore che conduce agli offset +3/+12 e al lookup signed. Budget: massimo 80 posizioni statiche distinte nell'unione fra trace root e tre finestre. Un match doppio, uno spostamento non comune, un offset non collegato o un trace fuori budget falsificano la predizione. Non verranno cercate firme sostitutive dopo l'osservazione dell'immagine 1.01.

## Procedura, controlli e stop

Verificare i pin; derivare e hashare localmente le due firme di lettura 2.02 e la firma di registrazione dal binding 0x20 fissato, poi eseguire una sola ricerca in OS 1.01. Controllare unicità/allineamento, controlli di offset shiftati e word invertite, spostamento comune delle tre ancore e un solo trace rooted da 256 byte; l'unione delle posizioni statiche del trace e delle tre finestre non deve superare 80. Usare il positivo 0x21 di PC1X-153 solo come riferimento metodologico già riportato, senza ripeterne la ricerca. STOP immediato per input mismatch, ambiguità o assenza di radice.

## Perimetro

Input ROM e dettagli restano local-only; in Git soltanto script, hash e conteggi. Nessun replay, hardware, MIDI, audio, semantica, unità, dominio o scrivibilità. Budget una ricerca e un giro di correzione. Gate completo dopo commit perché il delta include Python.
