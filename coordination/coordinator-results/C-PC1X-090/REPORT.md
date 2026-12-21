# C-PC1X-090 — Riconciliazione della mappa compatta Envelope

**Esito: `GO_STRUCTURAL_RECONCILIATION`.** I 17 candidati AmpEnv/Env Control aggiunti da PC1X-166/172 sono coerenti con il codice integrato e con le coordinate dell'atlante: 15 AmpEnv, 2 Env Control. Sommando i 39 ID mappati prima da C-PC1X-089, la copertura è **56/56 regole di localizzazione strutturale**. C-PC1X-089 resta corretto per lo stato delle prove disponibile allora.

Il controllo ha confrontato tutte le 17 righe della mappa PC1X-166 con `ENVELOPE_FIELDS`, tag/offset dell'implementazione e coordinate/width dell'atlante: **17/17 corrispondenti**. L'unione dei 33 mapping precedenti, dei 6 aggiunti in C-PC1X-089 e dei 17 Envelope è disgiunta e contiene 56 ID. Per alcuni tag l'effettiva disponibilità del campo dipende dal layer; 56/56 non significa che ogni campo sia presente in ogni Program.

La copertura **416/416** dei tag e dei candidati è riferita al verificatore PC1X-166/172 e non è stata rieseguita qui. PC1X-166 segnala inoltre che il consumer OS 1.01 del tag 0x20 non è verificato: la trasferibilità della posizione è strutturale tramite i record Primary identici. Questo controllo documentale non è una review indipendente completa di PC1X-166/172; entrambi i port risultano accettati in self-review.

Non cambia la classificazione dei campi: semantica, unità, dominio lecito, effetto runtime/audio, compatibilità generale e scrivibilità restano **UNKNOWN**; allowlist invariata, **0 promozioni**. Nessun firmware o byte raw è stato letto. Nessun codice di produzione modificato, hardware, MIDI, audio, emulatore, installazione o CI.

## Verifiche

- Confronto statico: atlante 56 ID; mappe precedenti 33 + 6; Envelope 17/17; famiglie 15/2; unione 56/56.
- Tabella del report sorgente PC1X-166 confrontata con tutti i 17 mapping locali: **17/17**.
- `python -m unittest tests.test_inspect_sound -q`: **14/14 PASS**.
- Gate `python tools/run_task_checks.py --base 903da0fce4a3b857c79e64765026598c6033a977`: **PASS 3/3 metadata-only** su `9a30d7b664ec7bcef0838c50f71f7776c27795b8`. `full-suite` e Android **NOT RUN**, come previsto dal gate focused per il diff documentale. Log: `%LOCALAPPDATA%/Temp/pc1x-checks-yu7v8ipe`.

Self-review del coordinatore, non review indipendente. I riferimenti e i commit esatti sono nel manifest.
