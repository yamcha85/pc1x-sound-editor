# PC1X-166 — Ispezione raw dei 17 campi Envelope nel report Android v3

Owner PC1X Next · P1. Dipendenze accettate: PC1X-115, PC1X-140, PC1X-153, PC1X-160, PC1X-163, PC1X-164 e C-PC1X-089.

## Obiettivo e prove di partenza

Rendere visibili, confrontabili e strettamente read-only nel rapporto Android i 15 candidati AmpEnv e i 2 Env Control rimasti fuori dalla localizzazione compatta. L'atlante v0.14 conserva gli ID e gli offset espansi; non promuovere semantica, range, unità o scrivibilità.

- PC1X-115: tag 0x21, payload 16 byte, allineamento integrale alla geometria espansa +102..+117 in 8/8 layer Solar Lead/Piano & Strings e controlli separati sui due campi tempo.
- PC1X-140: tag 0x20, payload 16 byte, allineamento integrale alla geometria espansa +70..+85 in 11/11 layer; +73→tag +3 e +82→tag +12.
- PC1X-153: provenienza dell'immagine ufficiale OS 1.01 e ancoraggio strutturale del writer/registrazione tag 0x21.
- PC1X-160/163: corpus factory OS 1.01; riprodurre localmente il confronto integrale delle 128 risorse Primary con OS 2.02 prima di trasferire una coordinata. Usare gli input fissati dai relativi manifest e non pubblicare immagini o byte.
- PC1X-164: ispettore Android per profili factory pinned OS 1.01/2.02, con dati raw e contesto fail-closed.

Mappa candidata da verificare contro gli ID/offset dell'atlante:

| Tag | Geometria espansa | Campo candidato | Offset interno |
|---|---:|---|---:|
| 0x20 | +70..+85 | `ampenv_natural_flag_candidate` +72 | +2 |
| 0x20 | +70..+85 | `env_control_attack_adjust_candidate` +73 | +3 |
| 0x20 | +70..+85 | `env_control_release_adjust_candidate` +82 | +12 |
| 0x21 | +102..+117 | `ampenv_loop_selector_and_count_candidate` +103 | +1 |
| 0x21 | +102..+117 | gli altri 13 candidati AmpEnv ai relativi offset atlas +104..+115 e +117 | offset atlas −102 |

La presenza di tag/byte o l'identità di factory Program non dimostra l'handler OS 1.01 per tag 0x20, comportamento runtime, unità o valori leciti. Dichiarare questa distinzione esplicitamente; tutti i nuovi campi rimangono `raw`/UNKNOWN e non editabili.

## Lavoro richiesto

1. Verificare hash pin dei due firmware e provenance locale; confrontare integralmente i 128 record Primary OS 1.01/2.02. Riprodurre il parsing dei 416 layer, unicità/bounds e presenza dei tag 0x20/0x21. Output aggregato soltanto; dettagli e input proprietari restano `local_only`.
2. Controllare che tutti i 17 ID e offset atlas corrispondano alla mappa sopra. Aggiungere estrazione v2/v3 read-only per i tag ancorati, fail-closed su tag duplicato/assente, dimensione errata, ambiguità o superamento dei confini.
3. Estendere lo schema del rapporto e l'ispettore Android con versione nuova, preservando la decodifica dei report v1/v2 esistenti. Presentare i nuovi campi con provenienza, interpretazione UNKNOWN e dominio di modifica UNKNOWN. Non modificare atlas, allowlist, catalogo dei 56 ID o serializer.
4. Aggiungere test sintetici positivi/negativi per coordinate, bounds, versioni e rifiuto di claim semantici; aggiornare QA Compose affinché mostri almeno un campo AmpEnv e i due Env Control. Verificare regressione OS 2.02 e report storico v2.

## Accettazione e arresto

- GO soltanto se i pin combaciano, i 128 Primary risultano byte-identici e i 17 offset sono univoci e bounded nei layer osservati; riportare copertura per campo. Se un prerequisito fallisce, fermare la promozione di quella coordinata e documentare il blocco.
- Il report v3 deve contenere 35 campi totali: 18 esistenti + 17 nuovi. I 17 restano byte raw candidati e read-only per OS 1.01 e 2.02; nessun range, unità, interpretazione audio, capability o scrittura.
- Eseguire i test specifici, build APK e gate locale `python tools/run_task_checks.py --base <SHA-inizio-task>`. Registrare SHA testato, esito/skip e limiti. Nessun emulatore installato, dispositivo, MIDI/TX, audio o prova fisica.
- STOP dopo questa integrazione circoscritta; nessuna ricerca/disassembly/replay aggiuntiva.

## Deliverable

`coordination/results/PC1X-166/REPORT.md`, `manifest.json` e verificatore riproducibile con input `%LOCALAPPDATA%\Pc1xResearch\PC1X-153\firmware.bin`, `PC1X-063\firmware.bin` e `PC1X-064\object-provenance-final.json`. Verificatore e output devono salvare solo conteggi/mappature; mai copiare firmware, dump o byte raw nel repository.
