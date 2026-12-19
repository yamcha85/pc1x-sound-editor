# PC1X-159 — Punti osservati degli effetti

**GO limitato ai punti riferiti sul pannello nel contesto della sessione.** Per Solar Lead User 001 con FX-B 18 Sax Chamber, i dump indicati nella sessione 9 novembre associano Reverb Time 1.0, 1.9, 3.0 e 5.0 secondi ai byte 05, 0E, 14 e 1B esadecimali all'offset Program-common 60. I valori 1.0 e 5.0 s sono prove richieste e dichiarate completate, non letture indipendenti del display per ogni frame.

| Contrasto | Differenza integrale corpo | Differenze integrali frame |
|---|---|---|
| 1.9 → 1.0 s | 60: 0E → 05 | 94: 39 → 15; 1417: 76 → 52 |
| 1.9 → 3.0 s | 60: 0E → 14 | 94: 39 → 51; 1417: 76 → 0E |
| 1.9 → 5.0 s | 60: 0E → 1B | 94: 39 → 6D; 1417: 76 → 2A |

I tre confronti, con ritorno baseline identico e checksum/packing validi, sono stati ricalcolati dall'auditor 152. Il byte adiacente 61 è invariato. La sessione successiva 10 novembre ripete il contrasto 1.9→3.0 s e il ritorno, ma usa frame con hash identici alla prima serie: è un riscontro di sessione, non una coppia binaria indipendente. I dati 1.0 e 5.0 s sono della stessa serie; non c'è holdout indipendente. Il cambio FX-A del 152 coinvolge più byte e un primo ritorno non identico, quindi non attribuisce da solo i default dei mix. Nessun nuovo replay.

Il catalogo read-only separato dall'atlante layer contiene i tre punti Mix Chorus del 157 e i quattro punti Reverb Time, ciascuno nel proprio Program/slot/effetto e OS riferito. Il decoder lascia raw e stato non verificato per valori non osservati, contesto discordante, OS ignoto, provenienza mancante o ritorno non esatto. Le stringhe di contesto sono dichiarazioni dell'utente del decoder, non attestazioni automatiche di hardware o audio. I test sintetici coprono i casi negativi e i punti inclusi. Nessun range interpolato o scrittura autorizzata.
