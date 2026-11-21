# C-PC1X-058 — Contratto di parità JSON ↔ UI read-only

**Owner:** ChatGPT coordinator. **Priorità:** P1. **Dipendenze:** C-PC1X-057 done. **Scopo:** eliminare ambiguità tra anteprima JSON di una AI esterna e disponibilità reale dei controlli PC1X.

## Output
- `coordination/coordinator-results/C-PC1X-058/json-ui-invariants.json`: invarianti machine-readable per identità, OS, layer, valori, prove e abilitazioni, senza inventare valori o offset.
- Report con controllo statico e limiti.

## Acceptance
1. Ogni `candidate_read_only` è visibile ma mai `canApply=true`; OS 2.02 e PC2 non promuovono OS1.01.
2. Hash del dump non dimostra identità di modello/OS/Program; unknown resta unknown.
3. Patch AI `dry_run` non implica Program installabile; input malformato, duplicato o fuori contesto è bloccato.
4. I test fisici, TX e serializzazione sono esplicitamente fuori scope; nessun cambiamento alla allowlist.
5. JSON sintatticamente valido e report documentale pubblicato.
