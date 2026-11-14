# PC1X-023 — inventario MIDI Android passivo, senza inviare messaggi

**Priorità 2 · pending · dipendenza PC1X-017.** Esecutore: PC1X Next, quando avviato esplicitamente dall'utente. Indipendente da PC1X-022 (UI diff offline).

## Obiettivo
Preparare nell'app Android **canonica** un pannello diagnostico touch-first per la scoperta delle porte MIDI Android esposte da interfacce USB-MIDI, senza collegare automaticamente una sessione PC1X, senza interrogare lo strumento e senza trasmettere alcun messaggio. È una fase preliminare alla validazione reale della connessione.

## Criteri di accettazione
1. Usare l'API Android MIDI disponibile al livello SDK già dichiarato dal progetto. Elencare i dispositivi/porte che Android espone, distinguendo tipo, disponibilità, numero di porte input/output e stato di connessione, con gestione hot-plug e rimozione. Non assumere che una porta enumerata sia collegata alla PC1X.
2. Produrre una UI Compose adattiva tablet portrait/landscape, pulsante di aggiornamento e indicazione esplicita **“diagnostica passiva: nessun dato MIDI inviato”**. Nessun bottone per inviare, patchare o richiedere dump.
3. Lifecycle corretto: registrazione/rimozione callback, nessun leak o apertura permanente di risorse; gestione assenza interfaccia e permessi/USB non disponibili con messaggi chiari.
4. Isolare l'inventario MIDI in una classe testabile; test JVM con provider fake per lista vuota, più porte, scollegamento e errori; test Compose strumentali almeno compilati, eseguiti soltanto se emulatore/tablet autorizzato presente.
5. CI Android verde e APK artifact; report e manifest in `coordination/results/PC1X-023/`, con screenshot soltanto se acquisiti. Dichiarare se l'enumerazione è stata provata solo con fake o anche con USB-MIDI fisica.
6. Vietato `MidiInputPort.send`, MIDI OUT, SysEx in uscita, richiesta di Program, scrittura PC1X, flash e qualsiasi test invasivo. Non attribuire compatibilità PC1X/OS 1.01/2.02 al solo riconoscimento di una porta Android.

## Passo successivo (NON incluso)
Una sessione separata, autorizzata e documentata, potrà verificare una **ricezione passiva** con tablet/interfaccia/PC1X reali, specificando modelli, porte e direzione dei cavi. Nessuna richiesta SysEx automatica.

## Coordinamento
Non modificare il task PC1X-022 in corso ad altri agenti. Registrare il risultato nel task e segnalare i limiti hardware. L'editing PC1X-018 rimane blocked.
