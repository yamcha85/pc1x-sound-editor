# C-PC1X-013 — Contratto read-only per la UI parametrica Android

**Owner:** ChatGPT coordinatore, solo coda C-PC1X. Missione v3.

## Scopo
Definire un DTO/contratto di presentazione indipendente dalla GUI e dall'AI che proietti il catalogo di candidati in schede ispezionabili senza trasformare la presenza di un offset in autorizzazione a modificare.

## Deliverable
- Specifica JSON machine-readable per record UI con identità, scope, provenienza, stato prove, accessibilità, blocco e dipendenze.
- Esempi sintetici validi e invalidi; validazione fail-closed del mapping dei 56 candidati.
- Handoff a PC1X-036/037, senza codice Android e senza duplicare i task Codex.

## Vincoli
Nessun dato proprietario, MIDI, SysEx, audio o prove hardware. Ogni campo candidato resta read-only; nessuna deduzione PC1X da PC2 o OS1.01 da OS2.02. L'assenza di record FX/Setup/controller non prova assenza del parametro nel dispositivo.
