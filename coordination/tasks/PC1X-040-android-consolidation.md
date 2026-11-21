# PC1X-040 — consolidare i branch Android in un unico ramo verificabile

**Priorità P0** · Owner PC1X Next/Codex · Missione V3. Dipendenze: PC1X-036, PC1X-037, PC1X-038 (consegne submitted sufficienti per avviare integrazione, non per approvarla).

## Obiettivo
Consolidare i lavori cumulativi 036→037→038 in **un solo branch di integrazione Android** basato su main corrente, mantenendo main stabile. Non avviare nuovi branch paralleli per le stesse funzionalità. Preferire il recupero selettivo del lavoro già presente in codex/pc1x-038-external-patch (che include 036/037) e preservare le modifiche concorrenti di main; non fare merge ciechi, reset o force push.

## Esecuzione Codex
1. Rileggere missione, regole e code; sincronizzare main e confrontare il diff del branch 038, inclusi file Android già modificati su main. Scegliere un **unico** branch di integrazione (es. codex/pc1x-040-android-integration) e dichiararlo nel report; non cancellare i vecchi branch finché non sono integrati.
2. Recuperare in modo non distruttivo catalogo read-only 036, editor TEST_ONLY 037 e parser/preview JSON 038. Risolvere i conflitti e preservare le funzioni Android già su main; mantenere le parti non verificate disabilitate o in sola lettura. Niente applicazione reale di patch, MIDI outbound, SysEx o hardware.
3. Eseguire build APK, test JVM, generatore catalogo --check, test JSON negativi e regressioni Android. Quando possibile, test strumentati emulatore/tablet con evidenza; non dichiarare test fisici non eseguiti. Se quota Actions esaurita, distinguere runner non avviato da failure di codice e usare prove locali quando disponibili.
4. Registrare diff e commit, manifest e REPORT con branch unico, commit base e HEAD, esiti test, eventuali conflitti e limitazioni; conservare un riferimento all'APK stabile precedente. Lasciare il branch per review senza fondere main se non verificabile.
5. Segnalare i gate residui per accettazione 036,037,038; nessuna promozione automatica. Evitare nuovo lavoro su split/loop/AI integrata/MCP.

## Criteri di consegna
Un solo ramo candidato, confronto verificabile con main, test documentati, blocco 0/56 scritture PC1X. Dopo accettazione e merge, riusare main per sviluppi sequenziali e branch brevi solo quando necessari. Non eliminare cronologia storica senza revisione.
