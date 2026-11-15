# PC1X-028 — Protocollo riproducibile di verifica Android ↔ PC1X in sola ricezione

**Priorità 1 · pending · dipendenze: PC1X-024 (submitted), PC1X-027 (accepted).**

## Obiettivo
Preparare un protocollo di prova **non invasivo** e un modello di evidenze per verificare in futuro, su tablet Android e Kurzweil PC1X reali, la connessione MIDI RX. Questo task produce **solo documentazione, test plan e validatori offline di report sintetici**: non avvia test hardware, non richiede accesso alla tastiera e non autorizza trasmissioni MIDI.

## Deliverable
1. Documento `docs/android-pc1x-rx-hardware-validation.md` con matrice tablet/modello Android, adattatore USB-MIDI, driver/transport, firmware PC1X dichiarato, modalità USB host, consenso opt-in, connessione e disconnessione, permission denied, hotplug, background/foreground, riconnessione. Distinguere `ANDROID_MIDI_RX` da `DEVICE_PC1X`.
2. Checklist operativa con **preflight senza trasmissioni** e criteri di stop: nessun invio di note/CC/SysEx, nessun flash/scrittura; non promettere compatibilità senza prova reale. Ogni prova su dispositivo reale richiede autorizzazione specifica e sessione dedicata.
3. Schema JSON e fixture sintetiche per report di evidenze con campi data, modello tablet/OS, interfaccia, porte, firmware noto/ignoto, consenso, risultati, errori, screenshot redatti e provenienza; non includere dump, payload MIDI o dati identificativi privati.
4. Validatore offline Python e test automatici per campi obbligatori, stati `not_tested`/ `passed`/ `failed`/ `blocked`, rifiuto di `passed` hardware privo di evidenza, coerenza delle sessioni, redazione privacy.
5. REPORT e manifest con CI/test verificabili; nessuna affermazione di test fisici effettuati.

## Accettazione
Schema/fixture/validatore e test eseguibili, documentazione chiara per tablet touch-first e test PC1X RX futuro, nessuna alterazione del trasporto o del dispositivo. Il completamento di PC1X-028 **non sblocca automaticamente** PC1X-014, PC1X-024 né certifica compatibilità OS1.01/2.02.
