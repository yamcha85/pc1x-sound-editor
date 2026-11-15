# PC1X-035 — Android Sound Design Brief generico, senza rendering o MIDI

**Owner esclusivo PC1X Next/Codex · Priorità 2 · dipende da PC1X-031 accepted.**
[Missione](../../docs/SOUND-DESIGN-MISSION.md) e [schema](../../schemas/sound-design-brief.schema.json).

Prototipare nella vera app Kotlin/Compose `android/` una schermata tablet touch che accetta **descrizioni timbriche arbitrarie**, incluse informazioni facoltative su artista, brano, minuto/passaggio, carattere, attacco/rilascio, brillantezza, corpo/distorsione, effetti, dopo-tocco e controllo live. **Non hardcodare Rudess o un altro artista.**

Produrre in memoria una bozza `Sound Design Brief` valida secondo lo schema JSON 0.1, con origine del riferimento e avvertenze sui controlli del motore PC1X ancora non verificati. Un campo reference audio può essere *descrittivo* o selezionare un file locale solo per metadati; nessun upload, download o analisi audio in questa fase. Una bozza ricetta è **research_only**, non Program modificato o generato.

Test Kotlin JVM del modello, Compose instrumented/emulator quando disponibile (con risultati XML reali), CI e APK. Preservare avvio MIDI offline e le funzioni preesistenti, non inviare niente. Documentare limiti nel report `coordination/results/PC1X-035/REPORT.md` + manifest; niente copy audio commerciale, SYSEX nuovi o DSP non validati.
