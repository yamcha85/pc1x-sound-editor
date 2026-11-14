# PC1X-011 — Primo prototipo Android TABLET offline

**Priorità 1 · Dipendenza PC1X-010 accepted · Esecutore PC1X Next.** Leggi AGENTS.md, docs/android-tablet-target.md, docs/android-tablet-implementation-plan.md e coordination/PROTOCOL.md.

## Scopo

Costruire il primo **progetto Android Kotlin + Jetpack Compose** nel repository, orientato a tablet. Non è un editor Windows. Non è un controller MIDI in questa fase. Usa solo **dati sintetici**; niente file proprietari, dump, firmware, audio o SysEx reali.

## Lavoro richiesto

1. Predisporre progetto Android in `android/` con Gradle wrapper/configurazione riproducibile, versioni Android Gradle Plugin/Kotlin/Compose coerenti e documentate, evitando segreti e binari non necessari. Se SDK non disponibile, documentare esattamente il blocco; non dichiarare build avvenute.
2. Creare una UI touch tablet-first: landscape con browser Program e Layer e pannello di dettaglio; portrait con navigazione adattiva. Visualizzare Program sintetici, layer, valori raw in esadecimale, offset e tier/provenienza; segnalare chiaramente che i nomi dei parametri PC2 non sono confermati PC1X.
3. Separare modello di dominio Kotlin/JVM immutabile dalla UI. Includere esempio deterministico di Program a 1 e 4 layer con dati sintetici e codici ignoti; nessuna funzione di editing che prometta scrittura o modifica della tastiera.
4. Preparare test JVM del modello e della mappatura campi, e se l'ambiente lo permette screenshot/test Compose/emulatore. Verificare leggibilità, selezione layer, scroll, error state e orientamenti. Nessun controllo di hardware.
5. App **offline**: nessuna permission INTERNET, nessuna permission o API MIDI, nessuna trasmissione SysEx, nessun network client, nessun caricamento di file PC1X reali nella prima milestone.
6. Aggiungere README `android/README.md` con requisiti, build, test, installazione su tablet quando realmente possibile, limiti, passi futuri e riferimenti alle prove.

## Accettazione

- Sorgenti Kotlin/Compose e struttura Android leggibili in `android/`.
- `coordination/results/PC1X-011/REPORT.md` con comandi realmente eseguiti, output ed eventuali impedimenti; `manifest.json` con file/hash/size e storage.
- Test JVM del core realmente eseguiti **oppure** dichiarazione esplicita di impossibilità tecnica; in quest'ultimo caso task blocked, non submitted come APK pronto.
- Build Android reale e test touch/emulatore solo se effettivamente eseguiti; non sostituire prove con screenshot generati o immagini illustrative.
- Nessuna interazione con PC1X, nessun MIDI, nessun file proprietario.

Il successo è il **primo prototipo offline**. Il controllo live, l'editor di Program e la compatibilità hardware restano milestone successive.
