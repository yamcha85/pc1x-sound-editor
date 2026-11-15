# PC1X-028 — protocollo e validatore metadati RX

| Prima | Dopo |
|---|---|
| Nessun protocollo RX condiviso con matrice di prove e criteri di arresto | Documento di preflight, consenso specifico, stati, direzione RX, permessi, hotplug/lifecycle, confini ANDROID_MIDI_RX/DEVICE_PC1X e stop senza trasmissioni |
| Nessun formato comune per le evidenze | Schema JSON v1, due fixture esclusivamente sintetiche e validatore Python offline, senza payload, percorsi o identificativi privati previsti |

Il validatore standard-library richiede un'evidenza riferita alla sessione per ciascun `passed`, vieta affermazioni DEVICE_PC1X positive nelle sessioni sintetiche, e richiede consenso, opt-in, setup coerente e risultati Android coerenti prima di un `passed` fisico PC1X. Campi non previsti, report grandi, chiavi duplicate, TX/scritture/flash, formati sospetti e riferimenti errati sono respinti. Un'osservazione è una dichiarazione dell'operatore: validare il report non verifica né l'evento fisico, il consenso, la redazione o l'autenticità di uno screenshot. Le euristiche privacy non rilevano ogni dato personale; serve revisione umana. Nessuna immagine o dato personale pubblicato.

## Verifica

- Commit sorgente `f5de9dfb8924e92c199da59c4fddb2d4db27d7cc`.
- `python -m unittest discover -s tests`: 176 test locali passati; 10 test specifici del validatore. Entrambe le fixture passano la CLI offline.
- Schema Draft 2020-12 e due fixture controllati localmente con `jsonschema` (dipendenza solo di verifica, non necessaria al validatore).
- CI dedicata: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43674866189 completata con successo.
- Nessuna modifica all'app Android né al trasporto, nessuna prova tablet, USB, PC1X o invio/ricezione MIDI. Non sblocca PC1X-014, PC1X-024 o PC1X-018 e non prova compatibilità OS.
