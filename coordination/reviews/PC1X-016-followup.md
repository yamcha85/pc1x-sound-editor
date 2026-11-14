# Review coordinatore — PC1X-016, riesame dopo PC1X-017 (14/11/2026)

**ACCEPTED limitatamente all'import offline read-only e ai test della codebase canonica.** Il blocco precedente relativo alla mancanza di sorgenti originali revisionabili è superato: `android/` ora contiene `it.giuseppe.pc1xcontrol` e [CI 43623114783](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43623114783) compila/testa questa app e produce un artifact APK.

Esaminati `AndroidResearchProgramImporter.kt`, `ResearchProgramImport.kt`, `LocalOpenDocument.kt` e test strumentale. Il picker `OpenDocument` aggiunge `EXTRA_LOCAL_ONLY` come hint non vincolante; l'import accetta URI `content:`, legge tramite `InputStream` senza permesso persistente, limita il file a 1500 byte e gestisce errori di formato, I/O e accesso. Nessuna scrittura su documento è presente nel percorso ispezionato. Il decoder usa `ResearchProgramCodec.frame` con formato sperimentale, non universale.

**Non verificato:** test strumentali compilati ma non eseguiti, UI SAF e rotazioni su tablet/emulatore (PC1X-014), compatibilità con dump reali PC1X/OS2.02, MIDI e controllo live. I 32 test che richiedono fixture private sono saltati in CI; non dichiararli superati. L'accettazione è circoscritta al codice offline e non equivale a prova hardware.
