# C-PC1X-057 — Contratto di promozione evidenze per parametri PC1X

**Owner:** ChatGPT coordinator. **P0.** Indipendente da task Android Codex; usa come fonte la consegna PC1X-047 senza modificarla.

## Obiettivo
Definire un gate machine-readable, conservativo e indipendente dall'app, per distinguere un campo visibile da uno scrivibile. Nessuna prova su PC1X, nessuna modifica alla allowlist.

## Output
`coordination/coordinator-results/C-PC1X-057/parameter-promotion-gate.json`: schema di checklist con prove obbligatorie, dipendenze OS/Program/layer/algoritmo, criteri fail-closed e stato iniziale 0/56. `REPORT.md` e `manifest.json`.

## Criteri
- Un'evidenza PC2/OS2.02 non abilita scrittura PC1X OS1.01.
- Il gate richiede identità del Program, baseline byte, singola variazione attribuibile, frame/checksum, readback, rollback, semantica, dipendenze e approvazione esplicita.
- UNKNOWN/missing/conflicting = blocked; nessun MIDI outbound o promozione automatica.
- Documentare controlli statici realmente eseguiti e limiti.
