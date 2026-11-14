# PC1X-020 — protocollo Program osservato, validazione header e vettori sintetici

**Esecutore:** ChatGPT coordinator (su richiesta diretta dell'utente). **Solo read-only offline**.

## Perché
I parser Kotlin e Python del Program osservato validavano solo parte del prefisso SysEx: i byte 2 e 8 rimanevano fuori dal confronto. La convalida parziale poteva scambiare per un Program supportato un frame con tipo/device non osservati.

## Svolgimento
1. Limitare i due parser di ricerca al prefisso **`F0 07 00 78 09 01 0A 01 02`** interamente osservato.
2. Estendere gli stessi vettori sintetici di `tools/generate_synthetic_codec_vectors.py` a **1,2,3,4 layer** e includere due header invalidi **`header_device`** (byte 2) e **`header_kind`** (byte 8), con packed data e checksum invariati.
3. Confermare il medesimo esito in `ResearchProgramCodecTest.kt` (Kotlin) e `tests/test_shared_codec_vectors.py` (Python).
4. Conservare immutabilità degli input, nessun cambio alla UI dell'editing, nessun export SysEx, invio MIDI, accesso hardware o firmware.
5. Verificare in CI la generazione deterministica del TSV, i parser e i test Android.

**Criterio:** tutti i nuovi vettori accettati/rifiutati allo stesso modo dai due parser, i 12 vettori preesistenti bit-identici, CI verde. Si tratta soltanto del formato osservato, **non** di una specifica universale Kurzweil né OS 2.02.
