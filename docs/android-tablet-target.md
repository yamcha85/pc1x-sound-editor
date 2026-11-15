# Priorità corrente: EDITOR COMPLETO DEI PARAMETRI, AI SEPARATA

L'app Android è un editor manuale e una piattaforma per applicare patch **da qualunque AI esterna o ChatGPT**, non un generatore timbrico automatico. Deve esporre gerarchicamente ogni campo noto con contesto, unità, range, dipendenze, stato di editabilità e documentazione; applicare modifiche solo a campi PC1X comprovati. Disegnare un formato di scambio machine-readable prima dell'eventuale MCP. No MIDI/SysEx outbound o Program write non autorizzati. [Missione v3](SOUND-DESIGN-MISSION.md).

---

# Integrazione obiettivi (15/11/2026)

L'app per tablet Android deve diventare un **Sound Creator**: a partire da descrizioni/riferimenti sonori variabili, aiutare a costruire un vero Program della **PC1X interna**, ricorrendo a ogni parametro profondo **verificato e realmente accessibile**. Non limitarsi a funzioni MIDI, interfaccia o alla clonazione di un unico artista. Priorità alla conoscenza dell'engine e alle prove audio. [Missione](SOUND-DESIGN-MISSION.md) · [Due code](../coordination/DUAL-QUEUE-RULES.md).

---

# PC1X — destinazione finale: app per TABLET ANDROID

**Decisione del proprietario (14/11/2026):** il prodotto finale è una app Android autonoma, pensata principalmente per TABLET, per leggere, modificare, gestire e controllare i suoni della Kurzweil PC1X. Non è un editor desktop Windows. La PC1X continua a generare il suono.

## Esperienza tablet-first

- Interfaccia touch ottimizzata per tablet, prevalentemente orizzontale (landscape) con supporto adattivo anche al verticale.
- Browser Program, elenco Layer e controlli di keymap/pitch/filter/amp/DSP/inviluppi/LFO/modulazioni navigabili senza precisione da mouse; pannelli affiancati quando lo spazio lo consente.
- Parametri riconosciuti con nomi e range solo quando validati; campi incerti mostrati con byte raw ed evidenza PC2 o PC1X.
- Salvataggi, backup, diff, anteprima, undo e rollback prima di qualsiasi scrittura reale.

## Architettura proposta

- Valutare Kotlin + Jetpack Compose, con UI tablet, core Program/SysEx testabile separatamente, storage locale offline-first e transport MIDI indipendente.
- Usare stessi test vectors sintetici in Python e Android; la UI Tkinter attuale non si riutilizza direttamente su Android.
- Tablet ↔ interfaccia USB-MIDI compatibile ↔ porte MIDI IN/OUT PC1X: la compatibilità precisa del tablet e interfaccia va provata e non è attualmente garantita.
- Distinguere tre capacità: edit offline del Program, trasmissione/salvataggio tramite SysEx, controlli MIDI in tempo reale. Non assumere che qualunque parametro sia modificabile in live.
- Bluetooth MIDI o wireless richiedono verifiche separate e non sono promessi per default.

## Perché esiste il viewer Windows

Il viewer Python/Tkinter è un laboratorio temporaneo per verificare parser, checksum, offset, test e regressioni. Completare la QA già assegnata, poi NON sviluppare un editor Windows completo come prodotto finale. Migrare per gradi verso Android.

## Milestone di prodotto

1. Architettura Android tablet-first e specifica codec neutrale rispetto al linguaggio.
2. App Android visualizzatore offline con dati sintetici: Program, Layer e parametri.
3. Editing offline con validazioni, test di roundtrip, undo e backup.
4. Prova di collegamento Android ↔ PC1X in sola lettura, con modello del tablet e interfaccia MIDI realmente compatibili.
5. Scrittura Program controllata solo dopo backup, rollback verificato e specifica autorizzazione dell'utente.
6. Controlli MIDI live soltanto se supportati dalla PC1X, testati sul dispositivo reale.
7. Verifica completa su tablet: ergonomia touch, riconnessione, errori, versioni OS 1.01/2.02 accertate separatamente.

**Sicurezza:** nessun flash, MIDI/SysEx in uscita o scrittura PC1X senza autorizzazione. Non pubblicare ROM, file SysEx, firmware o altri contenuti proprietari; rispettare .gitignore.
