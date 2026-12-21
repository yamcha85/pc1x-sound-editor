# C-PC1X-088 — Localizzabilità dei 56 campi dell'atlante nella geometria compatta e variabilità/co-variazione

## Obiettivo e contesto

Estendere l'analisi di variabilità/co-variazione (C-PC1X-084/085) oltre i 18 campi dell'ispettore v2, a quanti più campi possibile dei **56 dell'atlante v0.14**. L'atlante usa offset in geometria espansa (290+232·n); i record factory sono compatti (tag-chain). Questo task stabilisce **quali campi sono localizzabili nella geometria compatta factory** con le mappature già dichiarate e ne misura variabilità e co-variazione; i campi non localizzabili sono riportati come gap di mappatura. Offline e riproducibile. Nessuna semantica o scrivibilità.

Base `a2ca5b9d474ef4409a54a2063870cc0c4ac1ce03`. Dipende da C-PC1X-084/085/086/087 e da PC1X-160/161. Riusa i parser e le mappature esistenti, senza inventarne di nuove.

## Mappatura consentita (solo dichiarata)

Un campo è **localizzabile** solo se il suo `relative_offset` ricade in una regione già dichiarata dal codice accettato:
- blocchi `sound_inspection_extended.BLOCKS`: tag 0x40 [150,182), 0x50 [182,198), 0x51 [198,214), 0x52 [214,230), offset = rel − inizio blocco;
- tag nativi `inspect_sound.NATIVE_FIELDS`: 0x14 [46,54) offset {2,3,4,5,6}, 0x18 [38,42) offset {1,2,3}.

Nessun altro offset viene assunto. I campi fuori da queste regioni sono "non localizzabili" e restano gap dichiarato.

## Predizioni discriminanti

- Predizione: 25 campi nei blocchi + 5 LFO1 (0x14) + 3 FUN1 (0x18) = 33 localizzabili; i restanti 23 (LFO2, ampenv, env control, stereo enable) non localizzabili con le mappe dichiarate.
- Se un campo localizzabile risulta assente in tutti i layer o non deterministico, registrarlo come tale. Un NO-GO sul sottoinsieme non localizzabile è atteso e valido.

## Metodo

1. Verificare gli hash degli input (immagine `PC1X-153/firmware.bin` SHA `be39b32e…b7630`, provenance `PC1X-064/object-provenance-final.json` SHA `58ef70d7…8a318`). Fallire su mismatch.
2. Derivare la mappatura di ciascuno dei 56 campi dalle sole regioni dichiarate; elencare localizzabili e non localizzabili.
3. Estrarre i 416 layer compatti (tag chain) e, per ogni campo localizzabile, leggere il valore (big-endian se width 2). Calcolare presente/assente, valori distinti, min/max e classe di dominio come C-PC1X-084.
4. Co-variazione: per le coppie di campi localizzabili, purezza condizionata con filtro di supporto come C-PC1X-085; riportare le dipendenze forti.
5. Ripetere l'estrazione due volte per determinismo.

## Arresto e deliverable

- STOP motivato se un input manca o un record non è analizzabile.
- Deliverable: `atlas_locatability_audit.py` riproducibile, `REPORT.md` e `manifest.json` in `coordination/coordinator-results/C-PC1X-088/`. Output dettagliato `local_only`; in Git solo aggregati, conteggi, mappatura dichiarata e hash.
- Nessuna semantica, causalità, unità o scrivibilità; nessuna promozione allowlist. Nessun hardware, MIDI, audio, emulatore o installazione.
