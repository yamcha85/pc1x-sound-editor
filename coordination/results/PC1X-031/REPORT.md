# PC1X-031 — QA touch-first su emulatore tablet

**Eseguiti 5 test Android strumentali: 5 passati, 0 errori, 0 saltati.** [Run tablet 43699172363](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43699172363), [artifact originale con report e log](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43699172363/artifacts/14155423954), commit sorgente `f2b00d123ba06d4c418c7c463afa575d974f5583`. XML effettivo e cinque screenshot PNG verificati sono allegati qui. Test su emulatore, **non** sul tablet fisico.

## Configurazione e riproduzione

AVD Nexus 10, Android 11/API 30, x86_64 Google APIs, schermo virtuale 2560×1600 a 320 dpi; area app osservata 1280×728 dp landscape e 800×1208 dp portrait. CI Linux con KVM; `tools/run_android_tablet_ux_qa.sh` controlla che ADB veda un solo dispositivo `emulator-5554`, esegue le classi strumentali indicate e raccoglie le immagini. Workflow: `.github/workflows/android-tablet-ux-qa.yml`. Il job [build Android 43699172387](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43699172387) e il job MIDI fake [43699172271](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43699172271) sono riusciti. Build JVM/strumentale locale e 176 test Python locali riusciti.

## Cosa è stato osservato

| Area | Prova effettiva |
|---|---|
| App canonica e cold-start | `MainActivity` vera: stato UI `OFFLINE`, navigazione browser e cambio bank senza opt-in; nessun dispositivo fisico presente. Non è un monitor delle chiamate API: l'isolamento del manager è coperto separatamente da PC1X-030. |
| Orientamenti | Navigazione browser → Advanced → SysEx in landscape e portrait, selettori A/B visibili e raggiungibili; screenshot allegati. |
| Simulazione | Modifica slot, undo/redo, salvataggio, rotazione, ricreazione Activity e recupero del valore salvato in memoria privata dell'emulatore. |
| Diff e layer | Test **separati di componenti Compose** con fixture sintetiche: confronto A/B, selezione layer e anteprima. Non è stato esercitato il file picker SAF end-to-end. |
| Storage | Test Android separato con directory isolata per recupero archivio sintetico; nessun dump reale. |

## Difetti e limiti

- **Corretto — media:** nel browser portrait le etichette delle otto pagine erano troncate. Su larghezze sotto 1000 dp la selezione passa a due righe di quattro; il test controlla i caratteri visibili di quattro etichette e lo screenshot portrait mostra il risultato. Landscape del profilo provato resta su una riga.
- **Aperto — alta, funzionale:** non esiste un editor generale verificato dei Program PC1X; cronologia e slot mostrati sono una simulazione. PC1X-018 resta bloccato.
- **Aperto — media:** la ricreazione riporta il browser alla bank iniziale e chiude la navigazione avanzata; viene ripristinata solo la simulazione esplicitamente salvata. La persistenza dello stato di navigazione non è stata implementata in questo task.
- **Aperto — bassa/media:** testo dei suoni disabilitati in modalità offline a basso contrasto; intestazione Advanced molto compressa in portrait. Osservazioni visive, non misure strumentali di contrasto.
- I test controllano la visibilità e l'azione di elementi selezionati, non certificano target touch minimi, TalkBack, dimensioni carattere elevate, tutte le schermate o tablet fisici. Nessuna prova USB/MIDI o PC1X, nessun invio SysEx. Nessuna affermazione di compatibilità hardware/OS.

## Tentativi e integrità

Il primo [run 43688196972](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43688196972) ha passato i cinque test ma i file chiamati PNG contenevano un errore `run-as`, quindi non sono usati come screenshot. Un successivo tentativo di cattura shell è fallito; la cattura finale usa `screencap` in una directory temporanea dell'emulatore, verifica la firma PNG e ha prodotto le immagini allegate. Un controllo intermedio con `didOverflowWidth` ha segnalato overflow anche quando lo screenshot mostrava la label intera; la regressione finale verifica invece i caratteri effettivamente visibili. La coda iniziale ometteva owner e result_dir, causando errore nei test di struttura: i metadati mancanti del task sono stati completati e la suite è tornata verde.
