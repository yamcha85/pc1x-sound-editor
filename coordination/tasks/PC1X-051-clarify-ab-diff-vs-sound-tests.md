# PC1X-051 — Due suoni A/B direttamente nell'app, senza selettore file

**P0 · Codex · dipendenze PC1X-043 accepted; coordinarsi con PC1X-044 in_progress, senza duplicarlo.**

## Requisito dell'utente
L'utente NON vuole scegliere file A e B. Vuole due pulsanti chiari **«Suono A — originale»** e **«Suono B — nuovo»** per ascoltare sulla propria Kurzweil PC1X i due Program della prova. L'attuale `ResearchDiffPanel` in `Pc1xApp.kt` apre `LocalOpenDocument()`: è un comparatore di file, non la funzione richiesta. Non risolvere limitandosi a rinominare «Seleziona file A/B».

## Attività
1. Fare audit di `Pc1xApp.kt`, `ResearchDiffPanel`, delle risorse e dell'eventuale codice del task PC1X-044. Non modificare la coda o i file di PC1X-044 in_progress.
2. Definire nella UI principale Sound Design una sezione distinta **«Prova due suoni»** con due schede: A Program originale noto, B nuovo timbro progettato. Ogni scheda mostra nome, origine, disponibilità, compatibilità OS1.01, eventuale destinazione e motivi per cui la prova non è ancora possibile. Non richiedere all'utente di selezionare manualmente file SysEx per questa esperienza.
3. Preparare il flusso end-to-end con stati espliciti `not_ready`, `ready_for_review`, `awaiting_user_confirmation`, `verified`, `blocked`; lo stato deve provenire da dati reali del workflow, non da testo hardcoded che finga disponibilità.
4. Riutilizzare i payload solo quando esistono, sono verificati per PC1X OS1.01 e possono essere forniti localmente senza inserire dump proprietari nel repository. Se il Program originale è disponibile soltanto in locale, descrivere l'unico passaggio indispensabile di acquisizione/backup; non inventare byte né ricostruirli da hash.
5. **Non attivare invio MIDI/SysEx o scrittura Program.** Il pulsante «Invia/Prova» rimane disabilitato finché PC1X-044 non ha superato i gate tecnici e non è stato ottenuto consenso specifico per payload e slot per ciascuna prova. Un mock non deve apparire come suono realmente pronto.
6. Il comparatore SysEx A/B resta eventualmente accessibile in Diagnostica, chiaramente secondario, senza confonderlo con i due suoni. Non eliminarne la funzionalità se usata da altri flussi.
7. Test Compose/stati UI: nessun file picker al tap delle schede dei suoni, due schede sempre distinguibili, stato bloccato accurato, nessun MIDI TX, regressioni sul comparatore e build APK. Screenshot tablet se disponibili.

## Accettazione
- [ ] L'utente trova «Suono A» e «Suono B» nella sezione dedicata senza navigare tra file.
- [ ] Se i due suoni non sono ancora trasferibili, l'app ne mostra esattamente il motivo e disabilita l'azione, senza false promesse.
- [ ] I file picker esistenti non sono collegati ai pulsanti dei due suoni; comparatore isolato nella diagnostica.
- [ ] Test/build e prove riportati in `coordination/results/PC1X-051/REPORT.md` e `manifest.json`; stato `submitted` solo dopo consegna.
- [ ] Nessun MIDI outbound, SysEx, modifica slot o prova fisica senza autorizzazione esplicita.

**Priorità di prodotto:** l'utente deve poter scegliere un suono e provarlo sulla PC1X, non manipolare file. Questa UI è una preparazione sicura; il trasferimento reale dipende dai risultati di PC1X-044.
