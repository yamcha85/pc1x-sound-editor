# PC1X-168 — Validatore consultivo DSP (draft, self-review)

**Esito parziale: implementazione e test mirati PASS; replay reale e gate completo ancora da eseguire.** Base `3b7975c`, codice testato `e6a1c92f2a5a20848711f1cd99408e8919282f15`. I risultati C-PC1X-086/087 sono fonti dei domini marginali del corpus factory OS1.01, non una matrice di compatibilità.

- `tools/dsp_observed_domain.py`: classifica triple raw algoritmo/DSP1/DSP2, restituisce supporto per codice e intervallo di supporto congiunto. Il limite inferiore è max(0, nA+nB-N), quello superiore min(nA,nB); conteggi non pubblicati usano intervalli conservativi. Sono limiti aritmetici, non stime statistiche. Argomento OS/modello dichiarato, non attesta il dispositivo.
- Nelle 203 coppie interne ai domini marginali, 2 hanno supporto congiunto garantito (alg1/2/60: 25–99 su 219; alg4/23/42: 3 su 3, supporto debole); le altre 201 restano UNKNOWN senza replay. Codici fuori dominio sono NON OSSERVATI, non incompatibili.
- Opzione replay: riusa il loader C-PC1X-087 e gli hash input già fissati; verifica completezza delle triple e margini pubblicati; produce conteggi esatti senza esportare dump. Test di replay sintetico e test opzionale sui dati locali già pronti.
- Il planner `assess_sound_feasibility.py` espone l'advisory in donor_observations per layer. Nessuna modifica alle intenzioni, ai gate d'autorizzazione, all'allowlist, al formato Program o ad Android.

Esempio: `python tools/dsp_observed_domain.py --os 1.01 1 2 60`. Per risultato esatto, aggiungere `--image <firmware.bin locale PC1X-153> --provenance <object-provenance-final.json PC1X-064>`.

Test eseguiti su copia locale dei sorgenti e dipendenze Git: `python -m unittest discover -s tests -p test_dsp_observed_domain.py -v` (10 PASS, 1 skip); `python -m unittest discover -s tests -p test_sound_feasibility.py -v` (7 PASS, 1 skip). I due skip richiedono dati privati non presenti nell'ambiente. Full gate e Android NOT RUN: nessun checkout completo/SDK disponibile. CI da verificare. Prima di accettare o integrare, rieseguire sul checkout completo il replay, i test mirati e il gate `python tools/run_task_checks.py --base 3b7975cfcf26ff1257ef78844287fa892bd12179`. Nessun hardware, MIDI, file installabile o modifica dei Program. Nessuna promozione di capability.
