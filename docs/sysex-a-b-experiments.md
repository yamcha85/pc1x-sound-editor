# Esperimenti A/B sui Program SysEx


> **AGGIORNAMENTO POST-TEST PC1X NEXT (13/11/2026):** questo documento contiene una *fase storica* della ricerca. PC1X Next ha già eseguito dump reali e il validatore locale su OS 1.01 (byte 453 e 474, checksum/hash confermati dall'agente hardware). L'editor PC2 ha associato tramite variazioni isolate Filter Coarse al candidato 474 e due selettori keymap ai campi 448–449 e 452–453. **Non chiedere di ripetere i dump come se mancassero.** Per le conclusioni attuali e i tre livelli di prova, usa [l'atlante aggiornato](pc1x-layer-field-atlas.md) e [lo schema JSON v0.2](../schemas/pc1x-layer-field-atlas-v0.2.json). OS 2.02, stereo e scala del filtro restano aperti.

**Obiettivo:** collegare il codice individuato nel firmware OS alle strutture dei Program user-editable. La possibilità di esportare e reimportare oggetti SysEx è documentata sul PC1X. Il contenuto completo dei Program *non* è ancora caratterizzato.

## Prerequisiti

- Interfaccia MIDI che riceva i SysEx senza troncarli;
- backup completo di Program/Setup utente;
- slot di prova non importante;
- versione OS e Device ID annotati;
- verifica che i byte registrati siano completi (F0 iniziale, F7 finale).

## Acquisizione guidata, non invasiva

| Campione | Cambiamento rispetto a baseline | Domanda |
|---|---|---|
| A | Program utente appena salvato | Formato iniziale |
| B | Solo valore iniziale Knob C | Campo controller / checksum |
| C | Solo valore iniziale Mod Wheel | Indici / ordine campi |
| D | Solo nome Program | Struttura stringa |
| E | Solo ID/slot destinazione | Distinguere ID e contenuto |
| F | Solo parametro effetti (FX) | Dati DSP/effect |

Separare più messaggi nello stesso file; conservare ogni dump in locale, senza pubblicare sequenze proprietarie o dati personali.

## Che cosa cerchiamo

- Header, manufacturer, Device ID, command, object type, size, checksum;
- encoding e campo modificato byte per byte;
- campi non presenti perché risolti da riferimenti a programmi preset;
- eventuali blocchi di definizione filtri, envelope, DSP non offerti dal pannello;
- correlazioni tra routine del firmware OS e oggetti SysEx.

## Vincoli

Non proporre una patch binaria, un trasferimento MIDI o un flash prima di aver provato il significato dei campi, preservato gli ignoti ed eseguito una decodifica+ricodifica identica offline. Se troviamo che i Program PC1X non trasportano definizioni profonde, non dichiararli installabili: segnalarlo come limite architetturale.
