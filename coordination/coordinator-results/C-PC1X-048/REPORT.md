# C-PC1X-048 — hardening semantico fail-closed

Creati `tools/validate_pc1x_semantic_invariants.py` e `tests/test_pc1x_semantic_invariants.py` (cinque casi sintetici). Il controllo complementare allo schema JSON rifiuta: identificativi duplicati nello stesso contesto, versione OS del parametro incoerente con il documento, intervalli invertiti e bound frazionari dichiarati integer_range. Nessuna inferenza su byte PC1X, nessuna scrittura MIDI e nessun cambiamento Android.

**Prove:** cinque controlli equivalenti eseguiti in Python locale, tutti PASS; il test file committato non è stato eseguito come suite sul checkout GitHub in questa sessione. Resta da eseguire l'intera suite CI e integrare esplicitamente questo validatore nella futura pipeline: non basta lo schema da solo. 56 candidati, 0/56 writable.
