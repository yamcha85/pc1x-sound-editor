# PC1X-024 — implementazione avvio sicuro MIDI

**Esecutore:** ChatGPT coordinatore. Attività offline sul codice Android canonico, senza dispositivi connessi.

**Prima:** `MainActivity.onStart → controller.start → AndroidMidiManager.start` enumerava e apriva automaticamente le porte MIDI, in alcuni casi richiedeva permessi USB, e apriva anche un trasporto di trasmissione.

**Dopo:** lo stesso `onStart` chiama soltanto `MidiStartupGate.onForeground` senza aprire porte. Un tap esplicito nella schermata MIDI Setup avvia la **sola ricezione** via `AndroidMidiManager.start(receiveOnly=true)`. Alla sospensione app o `DISCONNECT MIDI` il gate chiude e resetta l'opt-in. La riapertura automatica all'hotplug funziona solo dentro la sessione RX autorizzata. MIDI TX è negato nel ramo Android MIDI e nel fallback USB diretto. Le funzioni tradizionali rimangono nel sorgente per valutazioni future, non sono abilitate da questo controllo.

Test fake JVM + test Compose strumentale compilabile; build Android GitHub Actions richiesta. Nessuna prova UI/hardware fisica, nessun invio di note, CC o SysEx. Le modifiche non stabiliscono compatibilità del PC1X.

[Analisi e limiti](../../../docs/android-safe-midi-startup.md).

## Follow-up 15/11: difesa diretta USB CH345 e selezione offline

Aggiunta una seconda protezione **all'interno di DirectUsbMidi**: l'istanza riceve `receiveOnly=true` dal manager, non seleziona l'endpoint USB OUT in questa modalità e `send()` rifiuta esplicitamente la chiamata prima di `UsbMidiPackets.encode` e `bulkTransfer`. `openPermitted()` può ancora reclamare l'interfaccia USB, e richiedere permesso dopo il tap, ma non invia payload MIDI. Aggiunte guardie `!started` per apertura programmata del device, cambio porta dalla UI e apertura RX ritardata dopo stop. Queste modifiche riguardano il percorso runtime, non soltanto test di testo.

I controlli automatici statici e i fake JVM non equivalgono ad un test USB fisico o ad un test strumentale Android; nessun dispositivo PC1X è stato contattato in questa sessione. La verifica CI dopo questo commit deve ancora essere confermata.
