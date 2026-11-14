# PC1X-012 — QA Android e CI

Workflow `.github/workflows/android.yml`: JDK 17, SDK 35, validazione wrapper, test JVM, build debug e artifact APK/report, con `contents: read`. La [run GitHub Actions 43606797008](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43606797008), commit 48b8967, è **success**: wrapper, compilazione, test e caricamento artifact completati. Il primo tentativo 43606721157 è fallito perché il setup SDK tentava il pacchetto obsoleto `tools`; corretto specificando i pacchetti SDK.

La verifica locale precedente con `aapt dump permissions` sull'APK riportava solo la permission interna `it.pc1x.offline.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`, senza INTERNET o MIDI. La suite Python del repository è passata: 152 test, con Capstone locale.

`adb devices` non mostrava dispositivi e l'emulatore Android non è installato nell'ambiente. Apertura, tocco, selezione, scroll, stato vuoto, accessibilità, rotazioni e dimensioni tablet non sono stati verificati; non esistono screenshot reali di questa sessione. La CI costruisce il prototipo ma non equivale a QA visiva o compatibilità con la PC1X. Nessuna connessione hardware, trasmissione MIDI o file proprietario.
