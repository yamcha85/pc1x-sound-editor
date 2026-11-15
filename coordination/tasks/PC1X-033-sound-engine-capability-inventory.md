# PC1X-033 — Inventario timbrico e parametri reali del motore PC1X

**Owner esclusivo PC1X Next / Codex · Priorità 1 · dipende da PC1X-019 (accepted).**
[Missione vincolante](../../docs/SOUND-DESIGN-MISSION.md). Nessun singolo artista è il target.

## Perché lo deve fare Codex

Richiede ispezione della GUI PC2 Manager, eventuali fixture locali legalmente possedute e/o strumenti desktop accessibili solo all'altro agente. Il coordinatore curerà separatamente sintesi documentale, standard e review; non duplicare i suoi C-PC1X.

## Obiettivo tecnico

Creare un inventario **musicalmente utile** di risorse e controlli della PC1X: famiglie Program/Setup, keymap/Sound ROM, layer, pitch, filter/DSP, amp, envelope, LFO, FUN/modulation routing, effetti, performance controllers e possibile accesso via editor/Program User/SysEx. Separare rigorosamente ciò che è documentato PC1X, osservato PC2, confermato hardware PC1X e ancora ignoto.

### Procedura

1. Leggere atlante v0.14/56, matrice PC1X-019 (allowlist 0/56), rapporto PC1X OS1.01, ricerca PC2 e manuali PC1X; evitare ri-etichettare vecchi campi come "nuove scoperte".
2. Per **almeno sei famiglie timbriche diverse** (lead, pad, piano, organo, basso, archi o FX), individuare gli elementi reali che permettono di progettare suoni credibili; riportare condizioni di Program, layer, algoritmo, OS, ROM/espansione se noto.
3. Tabellare i parametri per funzione timbrica, posizione/valore quando provato, unità, valore noto vs incerto, controllo da pannello/CC, editabilità profonda, rischio side-effects e dati necessari a validare.
4. Se disponibile, ispezionare **solo offline** l'editor PC2 Manager e/o file local-only di prova; non riutilizzare acriticamente mappe PC2 su PC1X. Se l'accesso GUI è bloccato, produrre comunque inventario documentale utile e motivare il limite.
5. Proporre dieci verifiche prioritarie: quelle che farebbero davvero la differenza nel sound design (ad es. keymap, filtri, amp envelopes, DSP, modulation), non altre schermate Android.

### Deliverable

`docs/pc1x-sound-capability-inventory.md`, `evidence/pc1x-sound-capability-inventory-v0.1.json` e `coordination/results/PC1X-033/REPORT.md` + `manifest.json`. Attestare prove locali solo se realmente eseguite, usare hash/metadati senza pubblicare dump o ROM.

**Vietato:** inviare MIDI/SysEx, modificare la PC1X fisica, registrare senza autorizzazione, creare file Program per installazione, fare flash. Un campo PC2 non può diventare DEVICE_PC1X per deduzione.
