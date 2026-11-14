# PC1X-017 — Una sola app Android reale: source provenance e CI

**Priorità 1, pending; dipende da PC1X-013.** Scopo: eliminare il rischio di sviluppare e validare il prototipo Android sbagliato.

## Situazione

Il REPORT di PC1X-016 identifica come destinazione reale l'app locale **PC1X Next** nella cartella `Kurz`, package `it.giuseppe.pc1xcontrol`, mentre `android/` nel repository di ricerca è un prototipo separato `it.pc1x.offline`. La CI del secondo non prova il primo. Il progetto originale è descritto come privo di repository/remote Git. Vedi [review PC1X-016](../reviews/PC1X-016.md).

## Attività consentite

1. Se la cartella originale è disponibile, esegui audit **solo lettura** di package, moduli, Gradle, dipendenze, manifest, asset, .gitignore e possibili dati sensibili/proprietari. Documenta quali file sono necessari per una build riproducibile e quali vanno esclusi. Non versionare file personali, chiavi, credenziali, ROM, firmware, backup SysEx o altre risorse proprietarie.
2. Proponi e, se sicuro e consentito, prepara un piano di versionamento e CI **dell'app originale**, preservandone identità e funzionalità. Non inizializzare o pubblicare indiscriminatamente la cartella originale senza un inventario verificato e autorizzazione appropriata. Non alterare la sua distribuzione/installazione sul tablet.
3. Se è possibile pubblicare **solo componenti generici, non sensibili e autorizzati** nel repository di ricerca, fornire un modulo portabile o patch testabile con test JVM, evitando di dichiararlo build dell'app originale. Per qualsiasi commit usare percorsi distinti e provenance esplicita.
4. Preparare workflow per test JVM, assembleDebug e artefatti APK **della codebase originale**, da attivare quando i sorgenti saranno accessibili; non spostare la CI esistente facendola passare per l'originale.
5. Documentare il percorso minimo per rieseguire PC1X-016 su sorgenti revisionabili e PC1X-014/015 su tablet/emulatore, includendo i blocchi effettivi e le verifiche già realmente eseguite.
6. Non aggiungere nuove feature UI o MIDI: priorità a un'unica fonte di verità, tracciabilità, test e non regressione.

## Consegna

`coordination/results/PC1X-017/REPORT.md`, `manifest.json`, documento `docs/android-original-app-source-plan.md` con inventario e piano, più eventuali patch e test riproducibili **solo se autorizzati**. Se la cartella originale non è accessibile, dichiarare blocked con evidenze e non inventare commit/build. Un piano accettato non equivale a codice originale versionato né ad APK verificato.
