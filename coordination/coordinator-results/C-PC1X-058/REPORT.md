# C-PC1X-058 — Parità contratto JSON / interfaccia Android

**Esito:** definito `json-ui-invariants.json` con sette invarianti di sicurezza e provenienza, derivati dalla missione V3, dalla baseline 56/0 e dal gate C-PC1X-057.

**Verifiche statiche:** il contratto contiene sette ID distinti C01–C07; copre visibilità read-only, non equivalenza hash/identità, differenza PC2/OS2.02, patch dry-run, unknown fail-closed, JSON malformato e promozione con gate. JSON scritto in formato sintatticamente valido tramite serializzazione JavaScript. Nessuna nuova esecuzione di test JVM/Android, nessun test hardware.

**Limiti:** specifica per revisione e test futuri, non collegata automaticamente al runtime Android; non abilita 56 parametri né alcuna scrittura. PC1X-048 resta submitted in attesa di QA SAF end-to-end (review in `coordination/reviews/PC1X-048-review-2026-11-21.md`).

**CI:** il controllo dei workflow associati al commit HEAD precedente `af1ac7e` non ha restituito run PR; ciò non dimostra che non esistano altri workflow o test. 
