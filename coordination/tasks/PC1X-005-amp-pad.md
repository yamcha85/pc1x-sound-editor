# PC1X-005 — Pad Amplification isolato, 0→6 dB

**Priorità 2 · Solo PC2 Manager offline, Solar Lead Natural ON**

PC1X-001 ha osservato Amp Pad `0dB→6dB` con unica differenza relativa **226 `00→01`** al file 50794, ma il file non fu riaperto né ripristinato. **Non è ancora una mappa verificata**.

Partendo da A1 stabile e riaperto, salva una copia con **sola modifica Pad** a 6 dB; chiudi/riapri, osserva la GUI, registra SHA-256 e delta byte-per-byte di tutti gli 82.752 byte. Riporta poi a 0 dB, salva/riapri e confronta intero file con A1. Se possibile, prova una seconda scelta del menu, con differenza isolata e reset. Controlla che il relativo **227** non cambi o annotane ogni variazione senza assumere che Pad codifichi il bit `0x04`.

Consegna `coordination/results/PC1X-005/REPORT.md` e `manifest.json` con screenshot, hash, diff e limiti. I file `.pc2` originali restano `local_only` salvo canale privato espressamente autorizzato. Niente test sulla tastiera.
