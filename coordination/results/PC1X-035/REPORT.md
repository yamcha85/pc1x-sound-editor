# PC1X-035 — Sound Design Brief Android

**Stato: `submitted` — in attesa della revisione del coordinatore.**

Codice verificato: commit `9a34f3e639c46e2762ea32b8682e824dcd0c601d`.

## Risultato

Nell’app Android Kotlin/Compose è disponibile una schermata offline raggiungibile dal browser Program. Raccoglie una descrizione libera del timbro e campi facoltativi per artista, brano, passaggio, descrizione di audio locale, carattere, attacco, rilascio, brillantezza, corpo/distorsione, effetti, aftertouch e controlli live. Non è hardcodificato alcun artista.

Il comando **CREATE BRIEF** produce in memoria un JSON con schema versione `0.1`, origine dichiarata del riferimento, caratteristiche lasciate `unknown` quando non dedotte e `installability: research_only`. Chiude la tastiera per rendere visibile l’anteprima. Il limite della richiesta principale è 1–3000 caratteri. La bozza non viene salvata e si perde uscendo dalla schermata o ricreandola.

Il campo audio accetta solo una descrizione testuale: non apre né legge file, non carica né analizza audio. Il risultato è un brief di intenti per una futura ricetta, non una configurazione con keymap, layer, DSP, filtri, inviluppi, LFO, modulazioni o effetti PC1X già mappati. Il codice dichiara esplicitamente che i controlli profondi restano non verificati e che nessun Program viene generato o inviato.

## Verifiche ed evidenze

| Verifica | Esito | Prova |
|---|---|---|
| Build Android, test JVM e APK debug | Passata su GitHub Actions per `9a34f3e` | [Workflow Android](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43716860367) |
| Test strumentali su emulatore tablet Android 11/API 30 | 8 test, 0 failure, 0 error, 0 skipped; include accesso offline al form, creazione del brief e presenza di `schema_version` nell’anteprima | [Workflow QA tablet](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43716860499); XML e screenshot in `evidence/tablet-ux/` |
| Anteprima dopo creazione | Tastiera chiusa; JSON e avvertenze research-only visibili | `sound-design-brief-preview-landscape.png` |
| Lifecycle MIDI simulato | Passato; nessun dispositivo PC1X coinvolto | [Workflow MIDI emulator](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43716860369) |
| Suite Python viewer/strumenti repository | Passata su `main` sincronizzato (`408a453`) | [Workflow suite repository](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43717543459) |

L’emulatore tablet ha riportato 2560×1600 pixel a 320 dpi. Le schermate sono prove sintetiche generate dal test Compose con una richiesta di esempio, non registrazioni di un timbro PC1X. L’APK debug (9.277.761 byte, SHA-256 `4f154f9f880e26654ce0e40df42530a7ed3fb72b8b4303597589d616c4efe84e`) è disponibile come [artefatto Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43716860367/artifacts/14163027462), con scadenza 2027-02-13. Non è stato installato su un tablet fisico.

La macchina locale non dispone dell’SDK/Java Android: build e test Kotlin sono quindi quelli eseguiti dal runner GitHub. Il tentativo locale della suite Python ha avuto 185 test riusciti e un errore ambientale per il modulo `capstone` mancante; il workflow repository, che installa la dipendenza, ha completato la suite con successo.

## Confini delle prove

- **Dati documentali:** schema JSON 0.1 presente nel repository; il modello genera i campi previsti per il brief e i test verificano i contenuti essenziali e la serializzazione.
- **Test sintetici:** test JVM, test Compose/emulatore e workflow MIDI simulato. Dimostrano il flusso software, non il comportamento timbrico del motore PC1X.
- **Osservazioni PC2 Manager:** nessuna nuova osservazione svolta per questo task.
- **Hardware PC1X:** non provato; nessun MIDI/SysEx inviato, Program scritto o audio registrato/analizzato.

## File principali

- Modello e serializzazione: `android/app/src/main/java/it/giuseppe/pc1xcontrol/pc1x/SoundDesignBrief.kt`
- Form Compose e anteprima: `android/app/src/main/java/it/giuseppe/pc1xcontrol/ui/SoundDesignBriefPanel.kt`
- Schema: `schemas/sound-design-brief.schema.json`
- Prove UI tablet: `evidence/tablet-ux/`
