# PC1X-032 — Ripristino navigazione tablet

Implementata la conservazione dello stato di navigazione attraverso `rememberSaveable`: bank selezionata nel browser, schermata browser/Advanced e tab Advanced. Nessuno stato di connessione, porta o gate MIDI viene salvato. Non vengono serializzati dump o dati di Program. Il Program attivo indicato dall'app resta stato temporaneo, non una lettura della tastiera.

## Prima e dopo

| Situazione | Prima | Dopo e verifica |
|---|---|---|
| Ricreazione Activity | Ritorno al browser/bank iniziali | Bank Orchestra e schermata Advanced/SYSEX o MIDI SETUP recuperate; ritorno al browser conserva Orchestra. Due test su Activity reale in landscape e portrait. |
| Nuova Activity senza bundle precedente | Browser iniziale | Browser Primary iniziale; provato all'inizio del test. Scelta volontaria di Primary e successiva ricreazione verificata. |
| Rotazione | Posizione poteva perdersi | Navigazione verificata in entrambi gli orientamenti e tramite ricreazione Activity. |
| MIDI | Avvio offline | UI OFFLINE dopo ricreazione; nessun opt-in e nessun invio. Non è una misura completa delle chiamate MIDI; isolamento API nel task PC1X-030. |

`rememberSaveable` usa lo stato salvato Android e può supportare ricreazione dopo morte del processo quando il sistema conserva il bundle: **process death non testata**, nessuna garanzia su arresto forzato, rimozione dai recenti o riavvio completo. Non è un archivio permanente. Pagina dei suoni, filtri, dialoghi, layer e selezione Program non sono conservati da questa modifica. Lo scroll Compose preesistente non è stato validato come requisito di persistenza.

## Evidenze e limiti

[Run tablet](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43702545444): 6 test, 0 errori/fallimenti/saltati, XML allegato, emulatore Nexus 10 Android 11/API 30. Due test sono flussi MainActivity; gli altri quattro componenti/storage sintetici. [Build](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43702545450) e [MIDI fake](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43702545518) verdi. Sorgente testata `ef558266404385d1e25c79cb6d7d9b555390eb52`; l'albero `android/` della consegna è identico a quel commit (`git diff ef55826 HEAD -- android`). Build e test Android locali riusciti; 180 test Python locali riusciti dopo aggiornamento coordinatore. Il dispositivo fisico non era collegato ad ADB: nessuna prova/installazione sul tablet o PC1X. Nessun invio MIDI/SysEx né dump reale. I test non dimostrano un editor sonoro PC1X completo.

Un [run successivo](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43702833469) è fallito perché `performScrollTo` era stato applicato alla label OFFLINE, senza un antenato semantico scrollabile; la sola modifica al test è stata annullata. L'implementazione Android è quella del run verde indicato sopra.
