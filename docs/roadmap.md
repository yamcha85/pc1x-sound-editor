# Roadmap — missione: parametri sonori profondi

[Metodo dettagliato](sound-engine-research.md) | [Program SysEx A/B](sysex-a-b-experiments.md) | [Schema per l'agente installatore](../schemas/sound-recipe-schema.json)

**Priorità:** firmware → routine/strutture di synth → definizione completa dei Program → possibilità di installare Program nuovi via SysEx.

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
- [x] Implementare un primo confronto offline di quattro ipotesi di packing 7→8 bit (non ancora verificato)
- [ ] Individuare routine del firmware che scrivono registri MABEL-2/LISA e gestiscono le voci
- [ ] Mappare CPU/MABEL-2/LISA/ROM/DAC
- [ ] Confrontare preset, Program utente e oggetti SysEx
- [ ] Documentare capacità e limiti dell'editing senza modifiche firmware
- [ ] Valutare in seguito un'eventuale Sound ROM aggiuntiva

## D. Handoff agente 2
- [x] Creare lo schema JSON preliminare con stato research_only
- [ ] Dimostrare decodifica/ricodifica identica di un Program reale
- [ ] Correlare almeno un parametro sonoro del dump con l'implementazione nel firmware
- [ ] Verificare import di un Program di prova in uno slot dedicato con backup

Niente scrittura in flash finché non esisteranno una motivazione tecnica e un piano verificato di recupero.
