# Roadmap

## A. Baseline e acquisizione
- [x] Identificare firmware ufficiale OS v2.02
- [x] Identificare manuale e schema Engine Board
- [x] Creare analizzatore ZIP/MIDI/SysEx **solo lettura**
- [x] Testare l'analizzatore su MIDI sintetici
- [x] Scaricare il firmware ufficiale su runner GitHub Actions
- [x] Eseguire l'analizzatore sul file .MID ufficiale e pubblicare il report Actions
- [x] Catalogare struttura, lunghezza e SHA-256 dei segmenti nel report

## B. Decodifica
- [ ] Individuare formato header/footer e vendor ID
- [ ] Ricostruire la codifica binario→7-bit della trasmissione SysEx
- [ ] Distinguere boot, engine e setup
- [ ] Identificare indirizzi di caricamento e dati rispetto al codice Motorola 68k

## C. Generazione dei suoni
- [ ] Mappare CPU/MABEL-2/LISA/ROM/DAC
- [ ] Confrontare preset, Program utente e oggetti SysEx
- [ ] Documentare capacità e limiti dell'editing senza modifiche firmware
- [ ] Valutare in seguito un'eventuale Sound ROM aggiuntiva

Niente scrittura in flash finché non esisteranno una motivazione tecnica e un piano verificato di recupero.
