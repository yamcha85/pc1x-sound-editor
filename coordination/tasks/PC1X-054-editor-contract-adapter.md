# PC1X-054 — Adapter typed editor e contratto dipendenze (P1, Codex)

## Dipendenze
C-PC1X-060 completato; PC1X-037/038/040 **accepted** e PC1X-049 accepted. Non partire prima dei gate; non duplicare editor staged esistente.

## Obiettivo
Integrare nell'app Android il contratto semantico versionato di dipendenze e tipi, mantenendo tutti i campi non verificati read-only. La UI deve distinguere parametri sconosciuti, documentati, osservati e verificati su PC1X OS1.01.

## Lavoro richiesto
1. Audit `ParameterCatalog.kt`, `ParameterCatalogPanel.kt`, sessione offline editor, preview JSON e relativi test. Proporre mapping ID stabile, senza duplicare source of truth.
2. Parser Kotlin del contratto C-PC1X-060: validazione schema/versione, ID univoci, riferimenti, enum e scope; errori leggibili e fail-closed su unknown/cicli.
3. Presentazione gerarchica Program→layer→algoritmo→blocco→parametro, con tipo/unità/range solo se documentati; motivo del blocco e provenienza; ricerca e filtri esistenti preservati.
4. Se e solo se capability verificata da evidence allowlist, staged edit typed con validazione, preview, undo/redo; con allowlist attuale 0/56 ogni controllo di editing deve rimanere disabilitato. Nessun serializer installabile né TX.
5. Test Kotlin JVM per parser, OS mismatch, unknown, dipendenze cicliche, capability falsa; Compose su tablet/emulatore per breadcrumb, cambio algoritmo, rotazione, no regressione A/B e SAF.
6. Report reale con test/commit, screenshots non sensibili e manifest. Non dichiarare supporto hardware senza test autorizzato.

## Acceptance
Nessun controllo editabile per candidati, 0 TX, compatibilità con JSON esterno, messaggi chiari, build e test o limitazione esplicita. Nessun LLM/MCP/audio matching.
