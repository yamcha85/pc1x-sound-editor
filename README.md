# Kurzweil PC1X Research

Progetto indipendente di reverse engineering **non invasivo** del firmware e del motore sonoro Kurzweil PC1X. **Obiettivo primario: identificare e documentare i parametri profondi della sintesi (waveform, layer, filtri, inviluppi, modulazioni, algoritmi) anche quando non esposti sul pannello, e verificare se un nuovo Program possa trasportarli tramite SysEx.**

**Stato:** il firmware OS 2.02 ufficiale è stato analizzato automaticamente sul runner GitHub e i primi 35 blocchi di trasporto sono stati caratterizzati. La decodifica del payload in istruzioni/dati del motore sonoro è ancora in fase di ricerca. Il progetto non è affiliato a Kurzweil.

## Obiettivi

- Comprendere la catena tastiera/MIDI → CPU MC68331 → chip MABEL-2/LISA → Sound ROM → DAC.
- Analizzare il firmware ufficiale OS v2.02 fornito come archivio ZIP di file MIDI/SysEx.
- Ricostruire i messaggi SysEx logici (anche quando divisi in molti eventi F0/F7).
- Capire come vengono rappresentati Program, Setup e risorse timbriche.
- Verificare quali timbri aggiuntivi siano ottenibili con Program utente o espansioni ROM.
- Studiare i limiti tecnici di campioni nuovi o firmware modificati **senza fare flash dello strumento**.

## Ricerca approfondita del motore sonoro

**Risultato principale aggiornato:** il README ufficiale OS 2.02 conferma che il pacchetto PC1X include **Operating System + Preset Objects**. In parallelo, il parser sperimentale ha ricostruito con successo **138/138 Program SysEx PC2** (128 bitstream 7-bit, 10 nibble) e ha individuato il modello dimensionale `290 + 232×N` per 128 programmi GM. **Non è ancora stata dimostrata compatibilità del formato con PC1X.**

- [Nuovo rapporto: codec PC2, layer da 232 byte e candidati parametro](docs/pc2-object-codec-and-layer-analysis.md)
- [Rapporto firmware PC1X](docs/offline-research-2026-11-13.md)
- [Handoff all'agente che acquisisce i dump](docs/handoff-device-agent.md)

[**Piano firmware → motore sonoro → parametri profondi**](docs/sound-engine-research.md) · [Esperimenti A/B sui Program SysEx](docs/sysex-a-b-experiments.md) · [Schema di handoff fra agenti](schemas/sound-recipe-schema.json).

Il futuro agente di installazione è **separato**: riceverà solo Program e specifiche verificati, non firmware o ipotesi da flashare.

[**Milestone: checksum Program PC2 verificato e frame Flash PC1X confrontati**](docs/sysex-checksum-and-flash-milestone-2026-11-13.md).

**Ricerca periodica:** uno scan iniziale a 232 byte ha prodotto falsi positivi per pattern di due byte alternati. Dopo filtri sull'entropia e confronto con sette stride concorrenti restano **82 posizioni candidate**, localizzate soprattutto in specifiche regioni dei frame PC1X. **Non sono 82 Program identificati.** [Rapporto con i limiti](docs/pc1x-232-periodicity-research.md).

## Analizzare il firmware ufficiale

Gli script base richiedono Python 3.9+. Il disassemblaggio diagnostico opzionale usa `capstone>=5,<6`; nessuno degli strumenti trasmette MIDI.

~~~bash
python tools/analyze_firmware.py --download --output reports/official-firmware.json
python tools/analyze_firmware.py firmware/PC1X_COMB202.zip --json
python tools/triage_firmware.py firmware/PC1X_COMB202.zip --output reports/triage-firmware.json
python tools/inspect_engine_layout.py firmware/PC1X_COMB202.zip --output reports/engine-layout.json
# Per confrontare due dump REALI del PC1X (ricevuti dall'apparecchio):
python tools/diff_program_sysex.py A.syx B.syx --output reports/program-diff.json
python -m unittest discover -s tests -v
~~~

L'archivio viene scaricato da Kurzweil in firmware/ (ignorata da Git).
Lo script legge lo ZIP senza estrarlo su disco, conta i file MIDI, ricostruisce i messaggi SysEx e calcola hash, dimensioni, header e frammenti. Non trasmette MIDI.

**Esecuzione su GitHub:** apri la scheda **Actions** → **Analyze PC1X firmware** → **Run workflow**. L'azione scarica l'archivio sul runner e pubblica soltanto il rapporto JSON come artifact **pc1x-firmware-analysis**.

## Analisi PC2 Program (offline, senza tastiera)

~~~bash
python tools/decode_pc2_program_objects.py --output reports/pc2-decoded-programs.json
python tools/profile_pc2_parameter_candidates.py --output reports/pc2-candidate-parameter-offsets.json
# Confronto di piccoli fingerprint tra PC2 e PC1X, non installazione:
python tools/match_pc1x_pc2_fingerprints.py firmware/PC1X_COMB202.zip --output reports/cross-model-fingerprints.json
~~~

Sono metadati e statistiche relativi a Program ufficiali PC2; non producono Program PC1X pronti da inviare. Il checksum `xsum = sum(byte MIDI codificati) & 0x7F` e la rigenerazione byte-identica del payload sono stati verificati sui **138 Program PC2**. **Non** è una specifica installabile sul PC1X.

## Materiali e metodologia

- [Fonti](docs/sources.md)
- [Hardware](docs/hardware.md)
- [Analisi firmware: metodologia e limiti](docs/firmware-analysis.md)
- [Primi risultati verificati OS 2.02](docs/observed-firmware-v2.02.md)
- [Roadmap](docs/roadmap.md)

**Importante:** il firmware OS aggiornabile NON coincide con i campioni nella Sound ROM. E non dimostra che il PC1X supporti oscillatori liberamente configurabili: è una domanda a cui deve rispondere l'analisi. La decodifica del payload SysEx e del codice macchina 68k richiede ulteriori studi. Non importare firmware, dump o schemi proprietari nei commit senza permesso/licenza.

## Trasporto firmware PC1X (dato verificato)

I byte 10–12 dell'header dei 35 frame dati, letti come valore base-128 a tre cifre, producono **32,64,...,992** nei primi 31 frame; gli ultimi quattro frame ripetono esattamente le unità 28–31. [Script di verifica](tools/verify_pc1x_flash_frame_sequence.py) · [rapporto completo](docs/offline-research-2026-11-13.md#nuova-verifica-del-campo-di-progressione-nel-trasporto-pc1x). **Non è ancora provato che il campo sia un indirizzo Flash.**

## Indagine interamente offline

I 128 Program SysEx ufficiali PC2 mostrano quattro classi dimensionali con campo 7-bit (offset 10–11) pari a **522/754/986/1218**, cioè uno scarto costante di **232 byte**, compatibile con un record per layer. È una **ipotesi PC2**, non ancora il formato PC1X. [Evidenze e limiti](docs/offline-research-2026-11-13.md).

Per la riproducibilità: [Program layout probe](tools/probe_program_layout.py), [README inspector](tools/inspect_official_readme.py) e [GitHub Actions](.github/workflows/analyze-firmware.yml).

## Prima prova pratica utile

Serve una **coppia di dump SysEx di Program esportati da un PC1X reale**: A = Program salvato in uno slot utente di prova; B = stesso Program con **un solo** controllo timbrico variato. Il tool `diff_program_sysex.py` rileva offset e bit cambiati; non invia messaggi MIDI. [Procedura dettagliata](docs/deep-sound-findings-2026-11-13.md#4-esperimento-decisivo-ancora-mancante-program-pc1x-ab).

## Sicurezza

Il progetto è solo lettura. Prima di qualsiasi futura prova sullo strumento reale, esportare via SysEx i Program/Setup utente. Non eseguire flash modificati in assenza di una procedura affidabile di ripristino.
