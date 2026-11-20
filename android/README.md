# PC1X Next

**Missione corrente:** [editor parametrico completo V3](../docs/SOUND-DESIGN-MISSION.md). Le precedenti funzioni performance sono contesto storico, non priorità di sviluppo.

Questa cartella è la sorgente Android canonica dell'app PC1X Next, package `it.giuseppe.pc1xcontrol`, che l'utente ha sul tablet. I dump e le fixture SysEx reali non sono inclusi nel repository. I test che richiedono tali fixture vengono dichiarati **saltati** quando i file non sono disponibili; i test con dati sintetici continuano a essere eseguiti. Per ripetere i test sulle proprie catture autorizzate, inserirle solo in locale sotto `app/src/test/resources/pc1x-fixtures/`, mantenendole escluse da Git. Le osservazioni sull'hardware nei documenti sono storiche, non attestano la versione attualmente installata.

**PC1X Next** è un'app Android nativa che trasforma un tablet in una superficie touch moderna per
la Kurzweil PC1X. Il collegamento operativo è diretto:

```text
Kurzweil PC1X ⇄ MIDI DIN ⇄ interfaccia USB-MIDI ⇄ USB-C OTG ⇄ tablet Android
```

Il PC Windows serve esclusivamente per sviluppo, build, installazione e diagnostica tramite ADB
wireless. Non trasporta MIDI e non comunica direttamente con la tastiera.

Il progetto usa Kotlin, Jetpack Compose, Android MIDI API e, per l'interfaccia CH345 provata sul
tablet, un trasporto USB Host compatibile. L'obiettivo è una control surface ispirata al modo di
lavorare delle workstation moderne, in particolare Korg Kronos 3, senza attribuire alla PC1X
funzioni o protocolli che non possiede.

## Funzionalità storiche (non attestano il comportamento della build corrente)

Le capacità TX, autoconnection, preset e performance elencate qui descrivono versioni precedenti o componenti conservati nel sorgente. La sessione attuale deve restare offline/receive-only secondo PC1X-024; nessuna prova hardware nuova è autorizzata.

- collegamento MIDI bidirezionale PC1X/tablet verificato sull'hardware reale;
- rilevamento automatico, connessione, scollegamento e riconnessione dell'interfaccia;
- ricezione e decodifica di Note On, Note Off, Control Change, Program Change, Channel Pressure e Pitch Bend;
- conservazione e visualizzazione HEX dei messaggi SysEx, senza interpretazione proprietaria;
- invio di Bank Select, Program Change, Control Change, note, Channel Pressure e Pitch Bend;
- browser touch senza scroll verticale, con griglia 4×4 e otto pagine per bank;
- bank Primary, Orchestra, Gen MIDI, Secondary e My Library;
- nomi dei Program della PC1X nelle bank documentate;
- avvio su `Primary 000 Stereo Grand`;
- preset applicativi `Rudess Lead` e `Sherinian Monster`, basati su Program PC1X documentati;
- modalità separata `Demo Mode` con una breve frase MIDI originale e comandi Play/Stop;
- arpeggiatore MIDI con BPM, divisione, direzione, ottave, Gate, Latch e stili Muse;
- fino a quattro zone touch per split e layer con Program, canale e trasposizione;
- modalità di zona Direct/Arpeggiator e preset Arp Left + Lead Right;
- MIDI Learn touch dei limiti di zona tramite due tasti fisici della PC1X;
- Keyboard Map grafica a 88 tasti per visualizzare split e layer;
- log Android filtrabile con tag `PC1X-MIDI`;
- SysEx Capture Vault per acquisire, esportare e confrontare dump raw con metadati e SHA-256;
- modalità landscape immersiva e schermo mantenuto acceso durante l'uso.

## Documentazione

- [Architettura e flussi](docs/ARCHITECTURE.md)
- [Protocollo MIDI e trasporto USB](docs/MIDI_AND_USB.md)
- [Build, ADB wireless e collaudo](docs/DEVELOPMENT_AND_TESTING.md)
- [Manuale d'uso dell'interfaccia](docs/USER_GUIDE.md)
- [Stato, limiti e roadmap](docs/STATUS_AND_ROADMAP.md)
- [Registro delle funzionalità](docs/FEATURES.md)
- [Piano Deep Synth](docs/DEEP_SYNTH_PLAN.md)

## Avvio rapido

Requisiti di sviluppo:

- Android SDK 35;
- JDK 17 o superiore;
- tablet Android con USB Host/OTG;
- Android 6.0/API 23 o superiore;
- interfaccia USB-MIDI bidirezionale.

Build da PowerShell:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
.\gradlew.bat testDebugUnitTest assembleDebug
```

APK prodotto:

```text
app\build\outputs\apk\debug\app-debug.apk
```

Installazione e avvio via Wi-Fi, solo con consenso specifico e verifica di compatibilità firma/dispositivo, sostituendo l'endpoint con quello mostrato dal tablet:

```powershell
adb connect TABLET_IP:DEBUG_PORT
adb -s TABLET_IP:DEBUG_PORT install -r .\app\build\outputs\apk\debug\app-debug.apk
adb -s TABLET_IP:DEBUG_PORT shell am force-stop it.giuseppe.pc1xcontrol
adb -s TABLET_IP:DEBUG_PORT shell am start -n it.giuseppe.pc1xcontrol/.MainActivity
```

Log MIDI:

```powershell
adb -s TABLET_IP:DEBUG_PORT logcat -s "PC1X-MIDI:I" "*:S"
```

L'indirizzo `TABLET_IP:DEBUG_PORT` è quello usato nell'ultima sessione documentata, ma la porta ADB
può cambiare dopo un riavvio. Consultare la guida di sviluppo per pairing e riscoperta.

## Regole progettuali

1. La UI non costruisce byte MIDI: usa l'API `Pc1xController`.
2. Il layer MIDI non contiene conoscenza funzionale specifica della PC1X.
3. Non viene inventato alcun protocollo SysEx Kurzweil.
4. I preset di My Library sono configurazioni temporanee lato app: non sovrascrivono la memoria
   interna della tastiera.
5. Ogni nuova funzione viene verificata offline/CI; prove sulla catena reale soltanto con autorizzazione specifica.
6. Ogni nuova funzione aggiorna `docs/FEATURES.md`, manuale, limiti e test applicabili.

## Identità applicazione

```text
Application ID: it.giuseppe.pc1xcontrol
Activity:       it.giuseppe.pc1xcontrol/.MainActivity
Versione:       0.1.0 (versionCode 1)
Log tag:        PC1X-MIDI
```

## Avvio sicuro introdotto dalla ricerca PC1X-024 (15 novembre 2026)

L'app si avvia **offline senza aprire automaticamente alcuna porta MIDI**. `ADVANCED → MIDI SETUP` mostra l'inventario passivo, distinto dal controllo `ENABLE MIDI RECEIVE ONLY`. Il tap abilita **soltanto l'apertura del percorso di ricezione**, senza apertura della porta TX e senza invio di Program Change, Note, CC o SysEx. Chiudendo/mettendo in background l'app, l'autorizzazione temporanea viene azzerata; serve un nuovo tap al ritorno. I controlli di performance e trasmissione rimangono nel sorgente ma **non possono trasmettere** attraverso questa sessione receive-only: una modalità TX richiederebbe una distinta progettazione e autorizzazione.

L'API diretta CH345 può richiedere accesso USB **solo dopo il tap di connessione**; la diagnostica passiva non lo richiede. Non interpretare il successo della CI come verifica fisica su PC1X, qualità MIDI, permessi del tablet o compatibilità OS2.02.

[Documentazione della milestone](../docs/android-safe-midi-startup.md).
