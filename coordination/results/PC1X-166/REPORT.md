# PC1X-166 — Ispezione raw dei 17 campi Envelope nel report Android v3

**Esito strutturale: mapping raw posizionale verificato; 0 promozioni semantiche o di scrittura. P2/P3 corretti, follow-up indipendente APPROVE; task accettato con self-review del coordinatore/esecutore.**

Il report `pc1x-sound-inspection/3` espone 35 campi per layer: i 18 già presenti più 17 candidati AmpEnv/Env Control. I report v1 e v2 restano decodificabili. I 17 nuovi campi sono byte raw, con interpretazione e dominio di modifica UNKNOWN; restano non editabili.

## Evidenza e copertura

`%LOCALAPPDATA%/Pc1xResearch/PC1X-062/venv/Scripts/python.exe coordination/results/PC1X-166/verify-envelope-map.py` ha verificato in memoria gli input locali PC1X-153 OS 1.01, PC1X-063 OS 2.02 e PC1X-064 provenance contro i pin SHA-256. I 128 record Primary sono byte-identici. Sul corpus OS 1.01, il parser compatto ha delimitato 416 layer: entrambi i tag sono unici, di 16 byte e bounded in 416/416 layer. Tutti i 17 campi sotto sono univoci e bounded in 416/416 layer; per l'identità byte-per-byte dei Primary la stessa posizione raw è trasferibile ai record OS 2.02.

| Campo candidato | Tag + offset | Offset espanso | Copertura |
|---|---:|---:|---:|
| `ampenv_natural_flag_candidate` | 0x20 +2 | +72 | 416/416 |
| `env_control_attack_adjust_candidate` | 0x20 +3 | +73 | 416/416 |
| `env_control_release_adjust_candidate` | 0x20 +12 | +82 | 416/416 |
| `ampenv_loop_selector_and_count_candidate` | 0x21 +1 | +103 | 416/416 |
| `ampenv_attack1_level_candidate` | 0x21 +2 | +104 | 416/416 |
| `ampenv_attack1_segment_time_candidate` | 0x21 +3 | +105 | 416/416 |
| `ampenv_attack2_level_candidate` | 0x21 +4 | +106 | 416/416 |
| `ampenv_attack2_segment_time_candidate` | 0x21 +5 | +107 | 416/416 |
| `ampenv_attack3_level_candidate` | 0x21 +6 | +108 | 416/416 |
| `ampenv_attack3_segment_time_candidate` | 0x21 +7 | +109 | 416/416 |
| `ampenv_decay3_level_candidate` | 0x21 +8 | +110 | 416/416 |
| `ampenv_decay3_segment_time_candidate` | 0x21 +9 | +111 | 416/416 |
| `ampenv_release1_level_candidate` | 0x21 +10 | +112 | 416/416 |
| `ampenv_release1_segment_time_candidate` | 0x21 +11 | +113 | 416/416 |
| `ampenv_release2_level_candidate` | 0x21 +12 | +114 | 416/416 |
| `ampenv_release2_segment_time_candidate` | 0x21 +13 | +115 | 416/416 |
| `ampenv_release3_segment_time_candidate` | 0x21 +15 | +117 | 416/416 |

Il tag 0x21 ha inoltre un ancoraggio strutturale OS 1.01 nei risultati PC1X-115/153. Per 0x20, la posizione OS 1.01 è trasferita tramite i record Primary identici: **non** è una verifica indipendente dell'handler/consumer OS 1.01. Per entrambi i tag, la corrispondenza byte e la presenza strutturale non dimostrano semantica runtime, unità, valori leciti, effetto audio o scrivibilità.

Il verificatore stampa solo pin, conteggi e coordinate; non salva valori raw, record o firmware. Non legge né sovrascrive `PC1X-163/detail.json`; la sua discrepanza hash locale preesistente resta irrisolta, mentre il confronto diretto degli input pin in questo audit ha riprodotto 128/128 record identici.

## Implementazione e verifiche

- `tools/inspect_sound.py --extended` emette v3; schema e test vietano claim semantici, domini noti e riferimenti non raw per i nuovi campi. Nel parser compatto, un tag assente, duplicato, di dimensione errata, ambiguo o fuori bounds non produce un valore noto; nell'espanso un anchor errato o troncato resta UNKNOWN.
- Android mostra la sezione “AmpEnv / Env Control” e continua a decodificare v1/v2. Il decoder v3 applica controlli di contesto, coordinate dichiarate, byte width e riferimenti raw canonici.
- Correzione P2: il decoder Android v3 vincola `reason` al contesto e alla disponibilità dei byte, `evidence_needed` al campo e `semantic.reason` al testo UNKNOWN canonico.
- Correzione P3: lo schema vincola ciascuna delle otto classi di campo alla propria motivazione canonica. Il test Python sostituisce, per tutte le 35 righe del confronto, `evidence_needed` con una motivazione canonica di classe diversa e verifica il rifiuto.
- Audit locale: **PASS**, 128/128 Primary identici; 416 layer; 17/17 coordinate 416/416; payload 0x20/0x21 da 16 byte, unici e bounded.
- Profili factory reali OS 1.01 e 2.02 generati in memoria: schema v3 **PASS**, 35 campi per layer e 17/17 campi Envelope raw noti; nessun valore è stato riportato qui.
- Gate `python tools/run_task_checks.py --base d4d7f539bfbb7ea0531ffb8536b782ca45f536bd`, sullo SHA sorgente **23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6**: **PASS 12/12, scope full**. Python: 514 test, 2 skip; Android PASS. Il primo tentativo sullo stesso SHA si è fermato perché l'ambiente non esponeva `ANDROID_HOME`; il retry, impostando solo per il processo il percorso SDK già installato, ha passato il gate. Log finale: `%LOCALAPPDATA%/Temp/pc1x-checks-pcb1eycn`.
- `assembleDebugAndroidTest` compila il test APK ma non esegue Compose. Il nuovo test Compose è stato aggiunto, non eseguito; nessun emulatore installato/avviato, dispositivo, MIDI/TX, audio, installazione, hardware o CI.

## Consegna e limiti

La self-review del coordinatore/esecutore è esplicitamente distinta dalla review indipendente separata. Il follow-up indipendente ha approvato il fix `23ac19e` senza rilievi, verificando l'associazione dei 35 ID alle otto classi e il test mirato Python (1/1 PASS). Non ha ripetuto il gate completo: il PASS 12/12 è quello eseguito dall'esecutore sullo stesso commit sorgente; Android, runtime Compose, CI e hardware non sono stati verificati dal revisore indipendente. PC1X-166 è accettato in self-review circoscritta, con i limiti sopra indicati. Nessun campo è stato aggiunto all'allowlist e nessuna capability o autorizzazione di modifica è stata introdotta. Firmware, provenance dettagliata e output raw restano `local_only`.
