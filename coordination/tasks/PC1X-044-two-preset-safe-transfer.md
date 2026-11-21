# PC1X-044 — Preparare due prove controllate di trasferimento Program su PC1X

**P0, Codex, dopo stabilizzazione PC1X-041.** Utente disponibile per ESATTAMENTE due prove fisiche future: (A) reinvio di Program User originale verificato e salvato; (B) Program con timbro nuovo progettato dal coordinatore. Questa disponibilita' NON autorizza TX automatico, invio ora, modifica firmware o invio di byte non verificati. Ogni prova richiede consenso esplicito sul payload e slot di destinazione al momento dell'esecuzione.

## Fase 1 — offline, senza MIDI TX
1. Audit dei dump PC1X OS 1.01 gia' disponibili e del codec, framing SysEx, checksum, ID dispositivo, bank/program address, readback e compatibilita' con hardware. Non caricare dump proprietari nel repo. Distinguere validazione strutturale da prova reale.
2. Preparare flusso Android *disabilitato per default* per import locale di un Program originale, preview del nome/slot/destinazione, backup e verifica, consenso separato e log, eventuale ripristino. Fino a prova positiva della sicurezza, solo dry-run, nessun TX.
3. Preparare ricetta sonora originale del coordinatore come specifica leggibile (lead espressivo e corposo). Non inventare offset o generare SysEx installabile da mapping incerti. Derivare una patch reale solo dopo evidenza verificata di modifica sicura o workflow ufficiale supportato.
4. Predisporre due checklist di prova con criteri stop: A roundtrip identico + readback, B suono diverso con controllo integrita'/rollback; nessuna terza prova implicita. Salvare backup originale prima di ciascuna prova, non sovrascrivere un preset diverso senza consenso.
5. Eseguire test offline con dati sintetici e controlli fail-closed, compilare APK e verificare UI/emulatore se disponibili. Consegnare report e manifest. Segnalare chiaramente quali gate impediscono ancora A/B.

## Criteri di accettazione
- Nessun TX reale durante il task, nessuna modifica della PC1X senza consenso specifico per ogni prova.
- Flusso non abilita trasmissioni non verificate, non altera slot o dati implicitamente.
- La prova B non viene spacciata per fattibile prima della verifica degli offset/codec e dell'applicabilita' OS 1.01.
- Se il dump originale non e' accessibile all'esecutore, chiedere soltanto il file locale all'utente nella fase di prova; non ricostruirlo da hash.
- Nessuna interferenza con la PR Android in corso, niente merge senza review.
