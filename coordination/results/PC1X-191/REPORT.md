# PC1X-191 — Pulizia calcolo consultivo DSP

**Accettato in self-review, non indipendente.** I due strumenti DSP ora condividono il calcolo dei limiti congiunti e della classificazione; restano distinti il replay su input fissati, la provenienza e le interfacce esistenti. Nessuna modifica alle capacità o all'allowlist.

Confronto diretto con il codice precedente: output completi identici per **203/203** combinazioni pubblicate, replay non verificato e cinque contesti negativi. Test mirati `tests.test_dsp_observed_domain`, `tests.test_dsp_published_advisory`, `tests.test_sound_feasibility`, `tests.test_inspect_dsp_domain`: **31/31 PASS**, inclusi replay del corpus locale e controlli di provenienza.

Gate completo su `708ba45f8b927c17faa8f9928c53a9a7b88057d2`, base `cc11a5f5ffa0ac4803df31ed78bd5b4e912a0f47`: **PASS 12/12**, Python **581 test, 2 skip**, Android test/build PASS; log `%LOCALAPPDATA%/Temp/pc1x-checks-am8gulh6`. Nessuna prova strumentale, installazione, dispositivo fisico o promozione di capability.

Gate metadata su `9d63eff763bafa729f671273803498d7735dd57a`: PASS 3/3; suite completa e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-qjvs8hij`.
