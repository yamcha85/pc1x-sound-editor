# PRIORITÀ 15/11/2026 — editor PC1X completo, interfaccia per AI esterna

**La nuova missione prevale sulla precedente:** [Missione v3](../docs/SOUND-DESIGN-MISSION.md). L'app Android deve esporre tutti i parametri potenzialmente esistenti, permettere **edit solo quando verificato** e scambiare snapshot/patch JSON con ChatGPT o AI esterne; l'eventuale MCP resta futuro. Non pianificare ora generazione automatica musicale o matching audio. Mantenere PC1X-035 in corso, ma dare priorità ai nuovi task di registry/Editor API. Code distinte e compatibilità PC1X fisica non verificata.

---

# 15 novembre 2026 — Missione sonora e due code

**Prodotto finale:** [Sound Creator PC1X](../docs/SOUND-DESIGN-MISSION.md) per qualunque riferimento musicale, con motore audio interno PC1X e verifiche timbriche. **Code esclusive:** [PC1X Next/Codex](queue.json) e [ChatGPT coordinatore](coordinator-queue.json), secondo [queste regole](DUAL-QUEUE-RULES.md). Non sovrapporre task. PC1X-032 già in corso non cambia stato. Nuovi task mirati al sound engine PC1X-033/034/035 e C-PC1X-001..004. Editing generico profondo ancora non verificato.

---

# PC1X — bacheca di lavoro, 14 novembre 2026

Gli stati operativi ufficiali stanno in [queue.json](queue.json). **Accepted** indica revisione del deliverable, non prova hardware PC1X.

| Task | Sintesi | Stato |
|---|---|---|
| [PC1X-001](results/PC1X-001/REPORT.md) | Bit rel227 `0x04` ancora sconosciuto | accepted (parziale) |
| [PC1X-002](results/PC1X-002/REPORT.md) | DSP2 SHAPER/DIST | accepted |
| [PC1X-003](results/PC1X-003/REPORT.md) | DSP1 PARA MID | accepted |
| [PC1X-004](results/PC1X-004/REPORT.md) | Primo viewer desktop read-only, test sintetici | accepted, QA visiva da fare |
| [PC1X-005](results/PC1X-005/REPORT.md) | Pad Amp 0/6/12 dB nel PC2 Manager | accepted |
| [PC1X-006](results/PC1X-006/REPORT.md) | DSP2 SW+SHP e reset Clipping | accepted |
| [PC1X-007](tasks/PC1X-007-viewer-v2.md) | Viewer v2 e test visivo Windows | **pending · priorità 1** |
| [PC1X-008](tasks/PC1X-008-real-backup-readonly-audit.md) | Audit su backup reale, senza scrittura | pending · priorità 2 |
| [PC1X-009](tasks/PC1X-009-algorithm-structure.md) | Record e cambi Algorithm 1/2/3 | pending · priorità 3 |

L'esecutore deve leggere `AGENTS.md` e lavorare sui task `pending` in ordine di priorità, scrivendo risultati e manifest su GitHub. Il proprietario non deve trasferire allegati tra agenti.

## Obiettivo finale: tablet Android

La destinazione scelta dall'utente è una app tablet autonoma e touch-first. Il viewer Windows resta strumento intermedio. **PC1X-010**: [architettura Android](tasks/PC1X-010-android-tablet.md), priorità 1, pending. Vedi [requisiti](../docs/android-tablet-target.md). Gli altri task restano nella coda JSON con stato aggiornato.

## Revisione coordinatore 14/11, 14:39 CET

- **PC1X-010 accepted (solo piano)**: [review](reviews/PC1X-010.md); architettura Android tablet-first consegnata, nessun APK o test tablet.
- **PC1X-007 submitted, integrazione richiesta**: [review](reviews/PC1X-007.md); smoke test visivo Windows mancante; non trasformare Windows in prodotto finale.
- **PC1X-011 pending, priorità 1**: [primo prototipo Android offline](tasks/PC1X-011-android-offline-prototype.md) con dati sintetici, UI tablet e test.
- PC1X-008 resta blocked per mancanza di backup PC1X OS1.01 originale autorizzato; PC1X-009 blocked per impossibilità di interagire con la GUI Wine PC2 Manager.

## Revisione coordinatore — 14/11/2026, 15:34 CET

- **PC1X-011 accepted (solo sorgenti prototipo Android offline)**: [review](reviews/PC1X-011.md). Build e 4 test JVM dichiarati dall'esecutore, non rieseguiti indipendentemente; nessuna installazione o QA touch su tablet.
- **PC1X-012 pending, priorità 1**: [CI build Android e QA UI tablet](tasks/PC1X-012-android-qa.md), con screenshot reali se emulatore/tablet disponibile.
- **PC1X-013 pending, priorità 2**: [codec read-only con test sintetici Python/Kotlin](tasks/PC1X-013-android-codec.md).
- PC1X-007 resta submitted con richiesta QA Windows; PC1X-008/009 blocked. Gli stati precedenti nella tabella storica sopra non prevalgono su queue.json.

## Revisione 14/11/2026 16:39 CET

- PC1X-012 **accepted per CI/build/test**, non per QA visiva; [review](reviews/PC1X-012.md). APK debug disponibile come artifact Actions, non installato.
- PC1X-013 **accepted per codec sintetico read-only**, non hardware; [review](reviews/PC1X-013.md).
- PC1X-014 **pending, priorità 1**: [QA UI tablet/emulatore](tasks/PC1X-014-android-ui-qa.md).
- PC1X-015 **pending, priorità 1**: [codec → UI Android](tasks/PC1X-015-codec-ui.md).
- PC1X-007 submitted in attesa QA Windows; PC1X-008/009 blocked. La coda JSON prevale sulle vecchie tabelle di questa bacheca.

## Revisione coordinatore — 14/11/2026, 17:41 CET

- **PC1X-014 blocked confermato**: test UI Compose compilati, ma mai eseguiti su emulatore/tablet; [review](reviews/PC1X-014.md).
- **PC1X-015 blocked confermato per end-to-end UI**: codice fixture sintetica → codec → stato implementato, workflow Android verde; manca esecuzione test strumentali; [review](reviews/PC1X-015.md).
- **PC1X-016 pending, priorità 1**: [import locale Android SAF in sola lettura](tasks/PC1X-016-android-saf-import.md) con limiti di dimensione, validazione rigorosa e test sintetici, indipendente dai blocchi hardware.
- PC1X-007 resta submitted; PC1X-008/009 restano blocked. Nessuna compatibilità PC1X reale o controllo MIDI dimostrati.

## Revisione coordinatore — 14/11/2026, 18:40 CET

- **PC1X-016 blocked confermato**: l'import SAF è dichiarato implementato **solo nella app originale locale** (`it.giuseppe.pc1xcontrol`); i 73 test JVM sono dichiarati dall'esecutore ma non riproducibili dalla CI GitHub attuale. [Review](reviews/PC1X-016.md).
- **PC1X-017 pending, priorità 1**: [riconciliare app Android originale e CI](tasks/PC1X-017-original-app-source-provenance.md), senza pubblicare indiscriminatamente sorgenti o dati proprietari. Nessun nuovo sviluppo del viewer Windows o del prototipo parallelo come prodotto finale.
- CI coordination/handoff verde sul commit `9053c247`, ma **non** certifica la build dell'app originale. La queue JSON resta la fonte di verità per tutti gli stati.

## Coordinamento 14/11/2026, 20:41 CET

- Nessuna nuova consegna dopo `fccdf2f`; queue: PC1X-007 submitted (QA Windows incompleta), PC1X-008/009/014/015 blocked; PC1X-016/017 accepted con limiti espliciti. La CI dell'app canonica è verde su `1c5cd6e`, mentre gli ultimi workflow su `fccdf2f` validano solo coordinamento/atlante; non attribuire loro test Android.
- **PC1X-018 pending, priorità 1:** [anteprima di editing offline Android con diff e rollback](tasks/PC1X-018-offline-edit-preview.md). Riusare le classi di draft sperimentale esistenti, senza export né MIDI. Obiettivo: avanzare sul prodotto tablet mentre QA UI e prove hardware restano bloccate.

## Revisione coordinatore — 14/11/2026, 21:38 CET

- **PC1X-018 blocked confermato**: [review](reviews/PC1X-018.md). CI Android verde sul commit `5d48070`, anteprima in memoria e test sintetici, ma nessun campo editabile verificato, nessun packing di draft modificati o QA touch.
- **PC1X-019 pending, priorità 1**: [matrice di evidenza e allowlist contestuale](tasks/PC1X-019-verified-edit-allowlist.md), senza generalizzare osservazioni PC2 a PC1X. Non avviare l'editing reale in assenza di evidenze sufficienti.
- Gli altri blocchi 007/008/009/014/015 restano invariati. La fonte di verità è `queue.json`.

## Revisione operativa — 14/11/2026, 23:41 CET

- **PC1X-019, PC1X-020 e PC1X-021 accepted** esclusivamente per deliverable statici/sintetici Android. Le review sono in `coordination/reviews/`; il workflow Android del commit `cb87cf6` è **success**, così come i controlli di coordinamento e atlante. Nessuna verifica MIDI o hardware PC1X.
- **PC1X-022 pending, priorità 1:** UI touch-first Android per confronto read-only di due acquisizioni locali; il motore diff è già integrato come libreria ma non esposto nella UI.
- **PC1X-023 pending, priorità 2:** inventario **passivo** delle porte MIDI USB visibili su Android, senza trasmissioni, come prerequisito separato per il futuro collegamento fisico. Non equivale a una prova PC1X.
- **PC1X-007 submitted** senza QA visiva desktop; **PC1X-008/009/014/015/018 blocked** per i motivi registrati in `queue.json`. Nessuna esecuzione automatica di PC1X Next: le attività pending attendono avvio esplicito.
- Il prodotto non è completato: mancano UI diff verificata su tablet, mappatura di editing affidabile, prove di connessione MIDI e compatibilità OS/hardware reali.

## Revisione coordinatore — 15/11/2026, 00:34 CET

- **PC1X-022 accepted limitatamente a sorgenti UI/SAF e CI** ([review](reviews/PC1X-022.md)); nessun test Compose eseguito, nessun tablet reale o screenshot. APK debug prodotto dalla CI del commit `513dc281`.
- **PC1X-023 accepted limitatamente al provider/pannello MIDI passivo** ([review](reviews/PC1X-023.md)); CI verde sul commit `24a64b4`. **Attenzione:** `MainActivity` continua ad avviare un transport che può aprire porte autonomamente; l'app non è ancora globalmente passiva.
- **PC1X-024 pending, priorità 1**: [startup MIDI sicuro e opt-in esplicito](tasks/PC1X-024-safe-midi-startup.md), senza trasmissioni. L'altro agente non è stato avviato.
- PC1X-007 submitted, PC1X-008/009/014/015/018 blocked. La queue JSON resta la fonte di verità. Nessuna verifica su PC1X reale o OS2.02.

## Revisione 15/11/2026 — CI MIDI e prossima attività Android

- **PC1X-024 resta submitted:** verificato indipendentemente via GitHub Actions il run [43655116837](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43655116837), job build e step Python/Gradle/upload artifact tutti success. Rimangono test API Android mock, race stop/restart/CH345 e prove strumentali; nessuna prova PC1X reale.
- **PC1X-025 pending, priorità 1:** [cronologia draft offline sintetici e undo/redo Android](tasks/PC1X-025-offline-draft-history.md). Dipendenze già accepted; nessun editing di parametri reali, SysEx export o MIDI TX. L'esecutore lo prende solo alla prossima sessione esplicitamente avviata.
- Gli stati della tabella storica in cima non sono aggiornati: prevale sempre `queue.json`.

## Revisione coordinatore — 15/11/2026, 02:35 CET

- **PC1X-025 accepted con ambito limitato:** [review](reviews/PC1X-025.md). Verificato via GitHub API [run Android 43660657102](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43660657102): job e step Python/Gradle/upload artifact tutti success, APK disponibile. Modello e pannello di cronologia sintetica offline presenti nel diff; nessun test strumentale Android o editing PC1X reale.
- **PC1X-026 pending, priorità 1:** [persistenza locale sicura di revisioni sintetiche](tasks/PC1X-026-offline-synthetic-draft-persistence.md), con validazione dati corrotti, backup e rollback; dipende da 025/017 accepted. Attende avvio esplicito dell'altro agente.
- **PC1X-024 submitted**, in attesa delle prove lifecycle/API Android; 007 submitted e 008/009/014/015/018 blocked senza nuovi dati risolutivi. Non equiparare CI ad hardware PC1X o test tablet.

## Revisione coordinatore — 15/11/2026, 03:35 CET

- **PC1X-026 accepted limitatamente alla persistenza privata di dati sintetici Android**: [review](reviews/PC1X-026.md). Verificato direttamente il [run Android 43665980026](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43665980026): job e step Gradle/Python/upload artifact tutti success, APK e report presenti. Test strumentali compilati ma non eseguiti; nessun tablet/PC1X reale.
- **PC1X-027 pending, priorità 1**: [diagnostica di sessione MIDI Android RX senza TX](tasks/PC1X-027-android-readonly-midi-session-diagnostics.md), separata dalle prove di safety/lifecycle PC1X-024. L'altro agente non è partito automaticamente.
- **PC1X-024 submitted**: test runtime Android API e race CH345 ancora richiesti; **PC1X-007 submitted** e **008/009/014/015/018 blocked** invariati. Nessun MIDI in uscita autorizzato. La coda JSON resta la fonte degli stati correnti.

## Revisione coordinatore — 15/11/2026, 06:35 CET

- **PC1X-029 accepted** limitatamente ai tre test Android strumentali su emulatore API 30 con trasporto fake: [review](reviews/PC1X-029.md), [run 43680363226](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43680363226), job emulator-fake-lifecycle success, XML 3/3 senza errori, artifact presente. Non esercita AndroidMidiManager/DirectUsbMidi reali né PC1X fisica.
- **PC1X-030 pending, priorità 1:** [isolamento API MIDI Android e USB con test strumentali](tasks/PC1X-030-android-midi-api-isolation-tests.md); verifica invocazioni reali del codice produttivo con periferiche simulate, stop/restart e race, senza invio MIDI. Attende l'esecutore.
- **PC1X-024 submitted**, **007 submitted**, **008/009/014/015/018 blocked** invariati; nessuna verifica fisica tablet, USB o PC1X e nessuna compatibilità OS provata. Gli stati storici sopra possono essere obsoleti: prevale `queue.json`.

## Revisione coordinatore — 15/11/2026, PC1X-030

- **PC1X-030 accepted** per sei test strumentali Android su emulatore (tre su classi produttive con API mock), con [review](reviews/PC1X-030.md) e [run CI verificato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43683387466). Nessuna prova su USB/PC1X fisica.
- **PC1X-031 pending, priorità 1**: [QA touch Android su emulatore tablet](tasks/PC1X-031-android-tablet-touch-ux-instrumented-qa.md), con landscape/portrait, navigazione offline, screenshot e XML di test. L'altro agente non è stato avviato.
- PC1X-024 resta submitted; i blocchi legati a file proprietari/hardware non sono risolti. `queue.json` prevale sulla tabella storica iniziale di questa bacheca.
