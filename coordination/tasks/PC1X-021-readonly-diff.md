# PC1X-021 — confronto in memoria di due Program (read-only)

**Esecutore:** ChatGPT coordinator, richiesto direttamente dall'utente.

Obiettivo: introdurre nella app Android reale un motore di diff affidabile tra due acquisizioni Program, limitato al formato osservato.

Criteri: riuso decoder Kotlin esistente; validazione di entrambi i frame; rifiuto header e body incompatibili; raw diff di **tutti** i byte decoded, offset layer candidati, SHA-256 e immutabilità; test solo sintetici. Nessun file proprietario, UI, editing, salvataggio, invio MIDI o flash.

Risultati in `coordination/results/PC1X-021/`, dettaglio in `docs/android-program-diff-readonly.md`. Stato di consegna `submitted` fino all'esito CI/review.
