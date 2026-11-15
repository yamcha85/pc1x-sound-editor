# PC1X-027 — Android: diagnostica di sessione MIDI in sola ricezione, senza invio

**Priorità 1 · pending · dipendenze PC1X-023, PC1X-024 (submitted ammesso dal protocollo).**

## Obiettivo

Avvicinare l'app Android canonica a una futura prova PC1X reale, aggiungendo una schermata touch-first di **diagnostica osservativa** delle sessioni MIDI già consentite tramite opt-in. Non duplicare PC1X-024 (cold-start, API/CH345 safety), non modificare il viewer Windows, non richiedere la tastiera fisica per il completamento software.

## Deliverable

1. Mostrare in UI Android stato della sessione RX (offline, richiesta permesso, connessione, disconnessione, errore), nome/identificatore non sensibile del dispositivo e trasporto, porta RX selezionata e contatori dei messaggi ricevuti. Il pannello deve essere chiaramente diagnostico, non una prova di compatibilità PC1X.
2. Usare il percorso MIDI RX già esistente e un componente di stato/aggregazione testabile separatamente con input **sintetici**. Non creare un secondo manager USB, non aprire porte autonomamente, non fare auto-connect, non cambiare il gate di consenso. Nessun pulsante per inviare note, CC, Program Change o SysEx.
3. Conteggi bounded e reset locale della diagnostica; evitare log persistenti di payload o dump privati. Gestire disconnessione, permission denied, lifecycle background/foreground, doppio opt-in e hotplug senza generare nuovi tentativi di connessione non richiesti.
4. Aggiungere test JVM per aggregazione, limiti, eventi concorrenti/obsoleti e nessuna chiamata al trasporto dal rendering; aggiungere guardie statiche dove utili e test Compose strumentale **compilabile** per gli stati UI. Non dichiarare test hardware o strumentali eseguiti se non lo sono.
5. Documentare in REPORT e manifest commit, evidenze, limiti, CI Android con link al run e artifact APK. Separare nettamente `ANDROID_MIDI_RX` osservato in software da `DEVICE_PC1X` verificato sul dispositivo reale.

## Accettazione

Sorgenti nell'app `android/` canonica, UI tablet leggibile, test JVM e CI Android verdi, nessun percorso di trasmissione introdotto, nessun auto-connect. Nessuna affermazione di compatibilità USB-MIDI/PC1X reale senza sessione fisica verificata e autorizzata. Le prove runtime API richieste da PC1X-024 rimangono in quel task e non sono soddisfatte da questa diagnostica.
