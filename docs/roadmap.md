# Roadmap — missione: parametri sonori profondi

**Stato 13/11/2026:** [ricerca offline](offline-research-2026-11-13.md) e [passaggio ad agente hardware](handoff-device-agent.md). Il README ufficiale conferma che OS v2.02 include *Preset Objects*, quindi la ricerca parte dai dati dei preset, non soltanto dal disassemblaggio della CPU.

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
- [x] Scansionare staticamente tutti i 35 segmenti e verificare i candidati opcode 68k con Capstone (nessuna routine ancora confermata)
- [x] Esaminare Program SysEx ufficiali PC2 come confronto (NON dichiarati compatibili con PC1X)
- [x] Creare un diff binario per dump Program PC1X A/B (solo lettura)
- [x] Verificare nel README ufficiale che il file OS 2.02 contiene anche Preset Objects
- [x] Correlare 128 Program PC2 in quattro classi; delta campo oggetto 232 byte (ipotesi record layer)
- [ ] Localizzare le strutture dei Preset Objects nel contenuto PC1X dell'aggiornamento
- [ ] Procurare dal secondo agente un dump Program reale PC1X e confrontare due stati di un solo parametro
- [ ] Individuare routine del firmware che scrivono registri MABEL-2/LISA e gestiscono le voci
- [ ] Mappare CPU/MABEL-2/LISA/ROM/DAC
- [ ] Confrontare preset, Program utente e oggetti SysEx
- [ ] Documentare capacità e limiti dell'editing senza modifiche firmware
- [ ] Valutare in seguito un'eventuale Sound ROM aggiuntiva

[Risultati verificati e vincoli](deep-sound-findings-2026-11-13.md)

## D. Handoff agente 2
- [x] Creare lo schema JSON preliminare con stato research_only
- [ ] Dimostrare decodifica/ricodifica identica di un Program reale
- [ ] Correlare almeno un parametro sonoro del dump con l'implementazione nel firmware
- [ ] Verificare import di un Program di prova in uno slot dedicato con backup

Niente scrittura in flash finché non esisteranno una motivazione tecnica e un piano verificato di recupero.
