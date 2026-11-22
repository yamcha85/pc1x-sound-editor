# PC1X-055 — Aurora Lead: preparare almeno una prova utente sicura

## Obiettivo
Permettere all'utente di provare concretamente Aurora Lead sulla Kurzweil PC1X OS 1.01, preservando Solar Lead in User 001. Prima fase: test Android offline immediatamente eseguibile, con istruzioni precise. Seconda fase (solo dopo evidenze e consenso specifico): prova sulla PC1X reale.

## Vincoli
- Missione V3: editor dei parametri, non sintetizzatore Android; no LLM/MCP integrato.
- Non confondere la card Aurora Lead, un JSON descrittivo, un Program PC1X valido e un suono effettivamente ascoltato.
- User 001 Solar Lead è presumibilmente presente ma non ancora verificato; non sovrascriverlo. Non presumere libero alcun altro slot User.
- Allowlist 0/56: nessuna modifica di byte o scrittura generica dedotta da PC2 o OS2.02.
- Nessun MIDI/SysEx outbound, Program write, flash, installazione o test fisico senza consenso specifico; niente dump/.syx/ROM/firmware/audio proprietari su GitHub.

## Fase A — test utente offline, priorità immediata
1. Ispezionare implementazione attuale di SOUND TEST A/B e release APK r3; determinare se Aurora Lead è solo etichetta/descrizione, recipe JSON o Program completo. Documentare file e commit.
2. Preparare un percorso utilizzabile dall'utente nell'APK disponibile per aprire Aurora Lead senza file picker, visualizzare provenienza, stato e limiti; se il percorso esiste, fornire istruzioni brevi e riproducibili, senza fingere che generi audio.
3. Eseguire build Gradle, test JVM/Android pertinenti e verificare APK/release con SHA e versionCode; se serve correggere UI, mantenere la funzione read-only e pubblicare APK solo dopo CI verde.
4. Preparare checklist test utente con esito atteso e raccolta feedback; evitare qualsiasi richiesta di invio MIDI.

## Fase B — preparazione futura prova hardware (bloccata finché non autorizzata)
1. Accertare se esiste un payload Program OS1.01 realmente utilizzabile; distinguere original known-good, Aurora Lead inventato e ipotesi non verificata.
2. Definire backup e rollback verificabili, controllo destinazione e conferma esplicita di slot libero, preflight formato e compatibilità; non usare User 001 come destinazione.
3. Se manca la prova dei campi modificabili, NON creare un falso Program Aurora Lead: descrivere blocco e minima evidenza necessaria.
4. Prima di qualsiasi trasmissione o prova fisica chiedere consenso specifico dell'utente su payload, destinazione e operazione.

## Consegna
REPORT.md con percorsi UI, evidenza sul payload, istruzioni test offline, test realmente eseguiti, rischi e blocker; manifest.json con artefatti solo metadata; aggiornare coordination/queue.json a submitted o blocked. Non toccare coda coordinatore. Non duplicare PC1X-053 (QA SAF) o PC1X-054 (adapter typed): questo task riguarda solo la prova Aurora Lead e i suoi gate.
