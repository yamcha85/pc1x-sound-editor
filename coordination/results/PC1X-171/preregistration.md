# PC1X-171 — Preregistrazione di riproducibilità sulla base aggiornata

## Base e portata

Task start: `95739be7dada502c58faeee2308b265de31f9a7f`; claim: `ad0a493`; branch `codex/pc1x-171-hardware-map-main`.

Questa consegna riporta sulla base aggiornata una mappa statica già prodotta e accettata in self-review nel branch locale `codex/pc1x-171-hardware-address-map`. Non è una nuova ricerca né amplia l’interpretazione. PC1X-166 è riservato alla distinta consegna Envelope sul branch remoto `codex/pc1x-166`; nessuna modifica a quel branch.

Il perimetro resta lo schema Young Chang PC1 Engine Board Rev A Ver. 1 e la configurazione OS 2.02 ancorata nel risultato PC1X-065. L’installato dell’utente, il jumper J2, OS 1.01, la semantica dei registri e il runtime restano fuori perimetro/`UNKNOWN`.

## Ipotesi riproducibili

1. I sette input local-only fissati dal manifest precedente conservano byte e SHA-256: i cinque riferimenti locali e l’aggregato descritti in `sources.json`, più il provenance pin PC1X-064. Qualsiasi mismatch arresta il riuso e non aggiorna la mappa.
2. Le sei finestre CPU half-open riprodotte dal reperto aggregato PC1X-065 coincidono con le regioni della mappa. Una discrepanza rende la portata NO-GO fino a chiarimento.
3. I test sintetici confermano i confini, i gap e il comportamento fail-closed del classificatore; ciò non prova una risposta hardware.

## Metodo e budget

- Riutilizzare `sources.json` e l’aggregato `memory-edges-v2.json` locale; eseguire un controllo degli hash/dimensioni e la ricostruzione delle sei finestre.
- Eseguire i test mirati e il gate `python tools/run_task_checks.py --base 95739be` sulla nuova base.
- Budget: zero fonti nuove, zero siti firmware nuovi, una ricostruzione locale e un gate. Nessuna scansione aggiuntiva se i pin non concordano.
- Risultato previsto: stessa mappa aggregata, nessuna promozione, nessuna nuova affermazione semantica. In caso contrario arrestare e documentare il mismatch.

Nessun dispositivo, test fisico, MIDI/SysEx outbound, scrittura, installazione, flash, audio o pubblicazione di firmware/dump proprietari.
