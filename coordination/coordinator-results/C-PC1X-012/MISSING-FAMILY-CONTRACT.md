# C-PC1X-012 — Contratto per lacune del catalogo (16/11/2026)

Questo documento è **solo specifica documentale del coordinatore**. Non è implementazione Android e non modifica PC1X-036/039 (coda Codex). La baseline di 56 candidati non rappresenta un inventario esaustivo della PC1X.

## Record richiesto per una nuova famiglia/capability

Ogni nuova voce di catalogo deve dichiarare almeno:
- `stable_id` e `family` (Program, Layer, Keymap, DSP, Filter, Envelope, LFO, Modulation, Amp, FX, Controller, Setup/Performance);
- `scope` (globale, Program, Layer, algoritmo, Setup o controller), distinguendo parametro del motore sonoro da controllo performance;
- `model` esatto PC1X, `os_version` noto/ignoto, `program_context`, `layer_context`, `algorithm_context`;
- `display_name`, `meaning`, `unit`, `type`, `range_or_enum` con valori `unknown` ammessi e mai inventati;
- `evidence` con provenienza, pagina/artefatto, natura PC1X diretta vs PC2 analogica, e `confidence`;
- `read_capability` e `write_capability` distinti; `write_capability=unverified` come default;
- `dependencies` e `shared_bit_or_offset_risks` anche se ignoti;
- `missing_proof` e riferimenti ai dieci gate della matrice di promozione.

## Stati di copertura per famiglia

`documented_pc1x`: fonte PC1X specifica, ma non implica lettura o scrittura verificata.
`analogous_pc2_only`: solo analogia PC2, mai promuovere automaticamente.
`candidate_unverified`: candidato visibile ma read-only e senza range scrivibile.
`unmapped`: famiglia attesa dalla missione ma non censita; non significa assenza hardware.
`device_verified_read`: richiede prova reale autorizzata e ripetibile.
`device_verified_write`: richiede tutti i gate e autorizzazione specifica, non assegnabile in questa fase.

## Gap da non nascondere in UI e report

1. FX: nessuna voce autonoma nel campione di 56; distinguere FX di Program da FX globale/Setup e controlli di routing.
2. Controller: distinguere sorgenti di modulazione interne, controller fisici e assegnazioni Setup/Performance.
3. Program/Setup: scope e persistenza da separare dai parametri Layer; non assumere quattro layer o algoritmi per ogni Program.
4. Keymap e dipendenze: evitare che un offset proiettato sia rappresentato come campo PC1X editabile.
5. Range/enum/algoritmo: `unknown` deve essere visualizzato come tale, non sostituito da slider abilitati.

## Criterio per chiudere C-PC1X-012

La baseline e i gap sono documentati, i controlli statici esistono; resta da attestare la CI dell'ultima revisione dei test. La chiusura documentale non deve essere confusa con il completamento di PC1X-039, con una prova hardware o con una promozione della allowlist (attualmente 0/56).

Nessun MIDI, SysEx, dump proprietario o scrittura Program in questa attività.
