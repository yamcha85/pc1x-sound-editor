# Analisi del firmware per accedere ai parametri profondi del suono


> **AGGIORNAMENTO POST-TEST PC1X NEXT (13/11/2026):** questo documento contiene una *fase storica* della ricerca. PC1X Next ha già eseguito dump reali e il validatore locale su OS 1.01 (byte 453 e 474, checksum/hash confermati dall'agente hardware). L'editor PC2 ha associato tramite variazioni isolate Filter Coarse al candidato 474 e due selettori keymap ai campi 448–449 e 452–453. **Non chiedere di ripetere i dump come se mancassero.** Per le conclusioni attuali e i tre livelli di prova, usa [l'atlante aggiornato](pc1x-layer-field-atlas.md) e [lo schema JSON v0.2](../schemas/pc1x-layer-field-atlas-v0.2.json). OS 2.02, stereo e scala del filtro restano aperti.

## Missione e confine del progetto

Obiettivo principale: capire come il firmware PC1X rappresenta e programma la generazione sonora, **anche oltre i controlli accessibili dal pannello**. In particolare cercheremo di identificare e, se tecnicamente possibile, documentare oscillatori/waveform, keymap, layer, inviluppi, filtri, modulazioni, routing DSP ed effetti.

**Da non confondere:** la presenza di questi concetti nel motore audio non prova che siano tutti parametrizzabili dal firmware o caricabili come oggetti User Program via MIDI. Su PC1X non è stato dimostrato un editing VAST completo; non ereditiamo automaticamente funzioni e protocolli di altri Kurzweil.

Un secondo agente userà **solo specifiche di formato verificate e ricette musicali validate** per costruire/importare oggetti Program via MIDI SysEx. L'agente di ricerca non trasmette nulla allo strumento.

## Domande tecniche critiche

1. Il firmware OS contiene **definizioni complete dei Program**, oppure semplici indici e valori di controller riferiti a programmi di fabbrica in ROM?
2. Quali *registri* o strutture in memoria vengono scritti per configurare MABEL-2/LISA e avviare una nota?
3. Esistono record distinti per keymap/sample, layer, algoritmi DSP, pitch, filtri, ampiezza, envelope, LFO e modulation routing? Con quali campi, range e unità?
4. Quali campi si possono modificare con Program SysEx ordinari, **senza** firmware flash o modifica hardware?
5. I limiti di editing sono solo nella UI, nel serializer SysEx, nella struttura Program, o nel motore stesso?
6. Quali waveform sono già fisicamente presenti in Sound ROM? Quali risorse dipendono dall'espansione Classic Keys?
7. È possibile creare un *nuovo suono strutturale* con risorse ROM esistenti, o soltanto variazioni timbriche di Program di fabbrica?

## Percorso sperimentale

### Fase 1 — estrazione offline

- Leggere ZIP OS 2.02 ufficiale e ricostruire correttamente F0/F7.
- Separare header, 35 blocchi dati e footer.
- Testare in modo **reversibile e offline** varianti 7-bit→8-bit e identificare eventuale packing, offset, checksum, compressione o cifratura. **Un formato di trasporto non è ancora un'immagine eseguibile.**
- Misurare somiglianze tra blocchi, firme di istruzioni Motorola 68k, distribuzione dei byte, tabelle e stringhe. Conservare hash e metadati nel repository, non il firmware proprietario.

### Fase 2 — disassemblaggio

- Individuare con evidenza l'architettura ISA e il layout del binario decodificato; testare endianness e possibili vettori eccezione.
- Importare blocchi **locali** in Ghidra con una mappa di memoria sperimentale e documentare gli indirizzi con livello di confidenza.
- Mappare le routine di caricamento Program, Note On, voice allocation, setup keymap, modulazioni, effetti e salvataggio/trasferimento SysEx.
- Correlare eventuali scritture MMIO ai bus da schema Engine Board e ai chip MC68331, MABEL-2, LISA e Sound ROM. Ghidra da solo non rivela automaticamente il comportamento interno degli ASIC.

### Fase 3 — Program SysEx A/B

- Salvare un dump **read-only** di un Program utente di prova.
- Generare un altro dump dopo aver cambiato **un solo parametro alla volta** via pannello: un controller, un FX, il nome, l'ID.
- Diff a livello byte/bit e round-trip: scoprire struttura oggetto, packing 7-bit, checksum, ID, riferimenti e campi.
- Collegare le strutture SysEx alle routine di import/export osservate nel firmware.
- Valutare se i Program ricevuti portano parametri DSP completi o solo macro/controller.

### Fase 4 — ricostruzione del sound design

- Documentare **solo campi confermati**: offsets, tipo numerico, unità, range, dipendenze e prova.
- Preparare test su **una copia** di Program in uno slot di prova, con backup e verifica visiva/audio.
- Se il formato permetterà parametri profondi, definire il compilatore di Program e il relativo formato di scambio con l'agente 2.
- Se il firmware prova che i programmi profondi risiedono esclusivamente in ROM non modificabile via SysEx ordinario, dichiararlo esplicitamente; studiare alternative senza promettere capacità inesistenti.

## Formato di consegna all'agente installatore

Vedi [sound-recipe-schema.json](../schemas/sound-recipe-schema.json) per lo schema iniziale. Il campo installability rimane "research_only" fino alla validazione sperimentale di parser, encoding, checksum e import sul modello PC1X/OS usato.

**Non confondere l'update del sistema operativo con un normale dump Program:** il Boot Block e la Flash OS non sono il canale previsto per installare timbri utente.

## Fonti

- [Kurzweil PC1X, scheda ufficiale](https://kurzweil.com/pc1x/)
- [PC1X Musician's Guide](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf), capitolo 4 ("The Program Editor" e "More About SysEx Dumps"), capitolo 5 (parametri)
- [Service manual PC2 Series](https://www.synfo.nl/servicemanuals/Kurzweil/KURZWEIL_PC2_SERVICE_MANUAL.pdf) — riferimenti hardware da correlare alle schede PC1X, NON sostituiscono la verifica sul PC1X
