# C-PC1X-089 — Audit delle mappature compatte residue dell'atlante

## Obiettivo e contesto

Proseguire C-PC1X-088: cercare localizzazioni compatte strutturalmente verificabili per i 23 candidati non mappati. L'atlante v0.14 e gli ispettori esistenti danno offset nella geometria espansa; la localizzazione richiede un legame verificabile fra offset e record tag-chain OS 1.01.

Base `05c9f2edd4ecb7b2c5f9f5f530f119adb564b4c9`. Dipendenze accettate: C-PC1X-088, PC1X-160, PC1X-161. Input fissi e strumenti: immagine PC1X OS 1.01 e provenance di PC1X-153/064; riusare `primary_records`, `walk_program_tags`, il parser compatto dell'ispettore e le mappature dichiarate. Tutto offline.

## Ipotesi discriminanti

- H1a: il byte candidato stereo a offset layer-relative 7 coincide con una posizione diretta nel blocco layer iniziale tag 0x09 da 16 byte.
- H1b: i cinque campi LFO2 a offset 56–60 hanno un ancoraggio compatto verificabile nel tag 0x15, distinto dal tag 0x14 già ancorato per LFO1. Predizione: dimensione registrata 8 byte e, quando entrambi sono presenti nello stesso layer, tag 0x15 univoco a +8 dal tag 0x14.
- Se un ancoraggio positivo manca, o la posizione è ambigua, i campi restano non localizzabili. La sola frequenza/co-variazione dei valori non vale come mappa.
- I 15 candidati AmpEnv (13 segmenti, Natural e loop/count) e i 2 Env Control richiedono un ancoraggio indipendente; non attribuire loro tag per analogia o vicinanza.

## Metodo

1. Verificare hash fissati: immagine `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`; provenance `58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318`. Fallire su mismatch.
2. Riprodurre il conteggio 416 layer Primary OS 1.01 e inventario tag per layer, senza salvare byte o payload.
3. Testare H1a/H1b con tag univoci, dimensioni registrate e bounds per layer; verificare due estrazioni identiche.
4. Se l'ancoraggio è positivo, misurare soltanto presenza, assenza, valori distinti e min/max dei 6 byte candidati, con output dettagliato `local_only`. Non aggiungere semantica, unità, causalità o scrivibilità.
5. Elencare i campi residui e la precisa evidenza mancante. Correggere nel report C-PC1X-088 l'errore di conteggio della famiglia AmpEnv, se confermato dall'atlante.

## Criteri e arresto

- Accettare una localizzazione soltanto con identità tag/offset, dimensione e bounds verificati. Un esito parziale o NO-GO è valido.
- STOP se un input non è disponibile o non coincide con i pin. Non avviare disassembly/replay, acquisizioni, test hardware, MIDI, audio, emulatore o installazione.
- Nessuna modifica all'atlante, allowlist, UI, parser di produzione o task PC1X Next.

## Deliverable

`coordination/coordinator-results/C-PC1X-089/atlas_residual_map_audit.py`, `REPORT.md`, `manifest.json`; output aggregato in Git e dettaglio solo `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-089/`. Test mirati: script riprodotto due volte, limiti positivi/negativi sui tag, gate unico `python tools/run_task_checks.py --base 05c9f2edd4ecb7b2c5f9f5f530f119adb564b4c9`. Registrare SHA, skip e limiti. Nessuna autorizzazione di modifica.
