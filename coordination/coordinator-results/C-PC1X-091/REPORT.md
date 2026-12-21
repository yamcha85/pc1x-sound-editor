# C-PC1X-091 — Consumer ENVCTRL 0x20 in OS 1.01

**Esito: NO-GO per il collegamento strutturale completo in OS 1.01.** Le tre ancore preregistrate (due letture candidate e registrazione 0x20) hanno corrispondenze allineate univoche, spostamento comune e controlli negativi superati. Il trace CPU32 rooted nell'entry inferita in OS 1.01 ha però raggiunto il limite di 80 posizioni statiche con percorso ancora pendente (`OS101_TRACE_LIMIT_REACHED`). Il criterio di arresto è rispettato: nessun aumento del budget, pattern alternativo o replay.

Il binding 0x20 → handler in PC1X-064 e il trace del gestore OS 2.02 in PC1X-140 sono stati ripresi da artefatti fissati; la ricostruzione dell'immagine 2.02 dall'archivio PC1X-061 coincide con l'immagine PC1X-063. Le tre firme sono state selezionate e congelate prima di accedere alla ricerca OS 1.01. I loro fingerprint restano nel file `local_only` `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-091/anchor-selection.json`; in Git non sono inclusi byte, indirizzi, disassembly o fingerprint.

La corrispondenza delle ancore e lo spostamento comune non bastano a dichiarare il consumer OS 1.01 verificato: il trace limitato non ha chiuso la progressione del cursore fino alle letture +3/+12 e ai lookup signed. PC1X-158 non ha inoltre ancorato l'entry point di avvio 1.01. **Nessuna semantica, unità, compatibilità runtime o scrivibilità è promossa; zero modifiche all'allowlist.**

## Verifiche

- Audit singolo: `audit_envctrl_os101.py --mode audit` → `NO_GO`, motivo `OS101_TRACE_LIMIT_REACHED`; output aggregato soltanto.
- Test sintetici mirati: 6/6 PASS.
- Gate sul commit sorgente `37eb169cda314cd5adb6cafe1379927bdbee93e0`: PASS 12/12, 550 test Python passati, 2 skipped; catalogo, dipendenze, controlli RX e task Android (`testDebugUnitTest`, `assembleDebug`, `assembleDebugAndroidTest`) PASS.
- Il primo gate era 11/12 perché `ANDROID_HOME` non era configurato. Con il SDK locale esistente indicato tramite variabile d'ambiente temporanea, senza modifiche al checkout o a `local.properties`, il gate completo è passato.
- Nessun replay, MIDI outbound, installazione, emulatore, prova fisica, acquisizione audio o controllo CI.
- **Self-review**, non review indipendente.
