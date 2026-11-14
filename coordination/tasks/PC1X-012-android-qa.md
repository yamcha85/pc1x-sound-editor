# PC1X-012 — QA Android tablet: build verificabile e test UI

**Priorità 1, dipende da PC1X-011 accepted.** Leggere docs/android-tablet-target.md e report/review PC1X-011. Non implementare MIDI né scritture PC1X.

## Attività

1. Aggiungere workflow GitHub Actions Android con JDK 17, Android SDK 35, Gradle wrapper validation se disponibile, esecuzione `android/gradlew :app:testDebugUnitTest :app:assembleDebug`, upload APK debug come artifact di CI (non nel Git) e report risultati. Usare permessi minimi e dipendenze standard, nessun segreto. Se il runner non consente build, registrare blocco con log.
2. In un emulatore Android realmente disponibile o tablet reale autorizzato, eseguire smoke test UI: apertura, Program 1/4 layer, selezione layer, raw/tier, scroll, stato vuoto, rotazione landscape/portrait e dimensioni tablet differenti. Screenshot soltanto reali, non sintetizzati o simulati; nessuna connessione PC1X. Se emulatore indisponibile, non dichiarare verificata UI.
3. Verificare accessibilità touch, testo lungo, scrolling e adattamento del layout quando stretto; correggere solo difetti dimostrabili. Test Compose strumentali se ambiente disponibile.
4. Controllare permission effettive nell'APK e mantenere assenti INTERNET e MIDI. Nessuna funzione di caricamento Program reali, editing o MIDI in questa fase.

## Accettazione

CI Android build/test **realmente eseguita** con link run e log; test UI documentati con evidenze reali oppure dichiarati non eseguiti. Report e manifest in coordination/results/PC1X-012. Se impossibile eseguire CI build, stato blocked e causa precisa. La QA visiva non può essere marcata completata sulla sola compilazione.
