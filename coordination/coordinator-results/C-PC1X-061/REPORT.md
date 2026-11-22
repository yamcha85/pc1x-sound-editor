# C-PC1X-061 — audit di conformità, prima fase (2026-11-22)

Stato: **avanzamento parziale**, non completato. Baseline verificata tramite JavaScript sui contenuti JSON originali restituiti dal connettore GitHub; non è un test Kotlin/Gradle né una esecuzione Python nel checkout.

- Catalogo Android blob SHA: `f447327abee1f602cab2413fd4b25578a436853d`; matrice blob SHA: `e0093b61f5a56841ae363937fa66e2748abfcbb0`.
- Baseline PASS: 56 ID univoci, corrispondenza biunivoca, categorie coerenti, 0 writable, ogni campo read-only e nessun TX/export installabile/staged edit.
- Gate addizionale PASS: per tutti i 56 candidati `valid_write_range`, `enum_verified_pc1x` e `units_verified_pc1x` sono null: non introdurre controlli typed fittizi.
- Mutazioni negative eseguite in JS e respinte (10): duplicate ID; write count; stage; transmit; installable; category; missing; invented range; invented units; wrong mode.
- Non verificati: schema JSON esterno e UI Android end-to-end, compatibilità OS, serializzazione, Python CI, dispositivo fisico. Nessun dato binario, nessuna trasmissione.

## Prossimo passo
Creare test riproducibile nel repo che verifichi le stesse invarianti insieme al contratto JSON esterno e lo esegua in CI; distinguere il catalogo di sola ispezione da una allowlist di scrittura hardware, che resta vuota. Non duplicare i task Codex 048/054.
