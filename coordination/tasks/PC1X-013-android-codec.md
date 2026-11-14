# PC1X-013 — Codec read-only Android/Python su vettori sintetici

**Priorità 2, dipende da PC1X-011 accepted.** Scopo: spostare il lavoro dal viewer Windows a un core Android verificabile e riutilizzabile. Nessun invio MIDI, modifica SysEx, firmware o test su hardware.

## Attività

1. Leggere parser Python, schema dell'atlante e docs/android-tablet-implementation-plan.md; definire in docs/pc1x-codec-contract.md formato e condizioni verificate, separando OS1.01 osservato, OS2.02 ignoto, PC2 editor e ipotesi.
2. Generare **vettori esclusivamente sintetici** con casi validi e invalidi: header, lunghezza, segmenti, bounds, layer, valori raw, errori/troncamento. Usare stessi input e output attesi per test Python e Kotlin, con provenienza documentata. Non copiare backup o Program proprietari.
3. Implementare decoder Kotlin/JVM **read-only** separato da Compose e MIDI. Nessuna inferenza silenziosa su campi ignoti; indicare offset, byte, provenienza e errori; validare dimensioni e limiti prima di leggere.
4. Eseguire test cross-platform dove strumenti disponibili e integrare nel workflow CI Android. Non affermare roundtrip o checksum SysEx verificati se non implementati/testati.

## Accettazione

Contratto codec, fixture sintetiche, test Python/Kotlin riproducibili e risultati verificabili, report e manifest in coordination/results/PC1X-013. Nessun editing, invio o connessione hardware. Se i dati non consentono una decodifica affidabile, riportare esplicitamente la parte rimasta opaca.
