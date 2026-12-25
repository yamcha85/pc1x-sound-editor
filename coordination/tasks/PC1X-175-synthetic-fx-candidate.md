# PC1X-175 — Candidato Mix Chorus esclusivamente sintetico

**Esecutore:** PC1X Next · **Priorità:** P0 (preparazione sicura dell'editing offline).

## Obiettivo e perimetro

Verificare, in test-only e su frame costruito in memoria, il round-trip del candidato raw osservato Mix Chorus body+56 da `0x32` a `0x00` (50% → punto dichiarato 0%) sotto contesto FX-A 200. Questo prepara un solo caso di modifica offline senza aggiungere una funzione usabile dall'app.

Prerequisiti documentali già disponibili: PC1X-147/152 attestano struttura/integrità e audit di coppie storiche; PC1X-157 riferisce i tre punti 0/50/100, checksum e restore esatto, ma limita l'evidenza a una serie dichiarata. Queste prove non danno scrivibilità o dominio generale. PC1X-098 resta sospeso: non riprendere la ricetta incrementale Solar Lead né il suo codec.

## Passi

1. Rivedere i report e i manifest di PC1X-147/152/157, il decoder `ResearchProgramCodec` e i test sintetici esistenti. Non leggere né copiare fixture/catture private, non rigenerare output storici e non invocare mutatori su input reali.
2. In un test JVM, creare deterministicamente un frame Form 1 sintetico con la forma osservata e contesto-candidato Solar Lead/FX-A 200; non salvare un file `.syx`.
3. Aggiungere solo un helper di test che rifaccia packing/checksum. Predire e verificare: round-trip baseline byte-identico; il candidato cambia il solo byte body+56 da 50 a 0; la decodifica ricostruisce tutti gli altri byte; frame/prefix/terminatore restano validi; checksum aggiornato; input sorgente immutato. Un frame corrotto o un valore fuori dai punti dichiarati non deve apparire come corrispondenza.
4. Conservare il risultato come dimostrazione di meccanica **sintetica**, non come prova di serializzazione PC1X o autorizzazione di modifica.

## Criteri, limiti e arresto

- GO ammesso soltanto per packing/round-trip e isolamento della mutazione nel fixture sintetico. Valore, label e contesto restano riferimenti raw osservati; nessuna semantica audio, dominio, compatibilità, persistenza o scrivibilità promossa.
- Nessun codice di produzione, serializer generico, UI/edit control, file candidato, mutazione di catture reali, esportazione, allowlist, MIDI, installazione o prova fisica.
- Se i controlli synthetic falliscono, fermarsi e documentare il difetto senza correggere o estendere il codec oltre questa forma. Budget: un helper e un test mirato; gate unico `python tools/run_task_checks.py --base <SHA-inizio-task>`.
- REPORT, manifest e self-review in `coordination/results/PC1X-175/`. La promozione futura richiede revisione separata e prove ulteriori.
