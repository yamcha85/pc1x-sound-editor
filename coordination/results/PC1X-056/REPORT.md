# PC1X-056 — dipendenze tra code

Il controllo risolve gli ID nelle due code, rileva ID duplicati, riferimenti mancanti e cicli anche tra code. I controlli di proprietà, stato e percorsi rimangono attivi. La dipendenza PC1X-054 → C-PC1X-060 è riconosciuta senza modificare le code.

Su Python 3.12.14, con jsonschema 4.25.1 e capstone 5.0.7, `python -m unittest discover -s tests -q` ha eseguito 296 test, 0 errori, 0 fallimenti, exit 0. Il comando include entrambi i validatori di coordinamento e i casi sintetici negativi.

Integrazione con main 065d3fe. HEAD sorgente verificato c6ca3e7471eacb03327c982e344e742c13e49f3e. Suite Python 296 test, 0 errori, exit 0. Gradle testDebugUnitTest e assembleDebug BUILD SUCCESSFUL, 129 test JVM, 32 skipped. Tablet non rilevato via ADB.
