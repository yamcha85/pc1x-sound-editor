# PC1X Sound Creator — Missione ufficiale

**Decisione del proprietario — 15 novembre 2026. Leggere prima di ogni task.**

## Obiettivo finale

Costruire un sistema capace di ricevere una richiesta in linguaggio naturale — per esempio «creami un lead simile a quello di un determinato artista in un brano», «un pad cinematografico», «un piano brillante», «un organo aggressivo» — e **progettare il miglior Program che il motore sonoro interno della Kurzweil PC1X possa realmente produrre**.

**Rudess è solo un esempio facoltativo.** Qualsiasi artista, canzone, passaggio, genere o semplice descrizione timbrica può essere il riferimento. Non sviluppare un imitator mono-artista.

Il prodotto finale è l'app **Android tablet** canonica `android/`. Il suono finale deve provenire dalla **PC1X reale**, non da sintetizzatori software esterni. Il Program ideale è richiamabile sulla tastiera, possibilmente senza tablet, quando l'hardware e il formato lo consentono.

Non promettere una copia perfetta di qualunque suono: waveform/keymap e Sound ROM, layer, algoritmi DSP, modulazioni, FX, polifonia e limiti di editing hardware possono impedirla. Dichiarare sempre ciò che è realizzabile, ignoto o impossibile con prova.

## Esperienza-obiettivo

1. **Richiesta:** testo libero, un artista e brano opzionali, un segmento preciso opzionale, oppure un campione audio locale fornito legittimamente dall'utente. Non dichiarare di aver ascoltato un brano senza analizzarne davvero l'audio.
2. **Analisi musicale:** carattere, attacco/release, spettro/brillantezza, corpo, distorsione, modulazione, dinamica, espressività, aftertouch, spazio, routing e FX; distinguere ascolto da inferenza testuale.
3. **Piano PC1X:** scegliere Program/keymap e layer che esistono nella ROM, filtro/DSP, pitch, amp/inviluppi, LFO, sorgenti di modulazione, FUN, effetti e controlli **effettivamente disponibili**.
4. **Ricetta verificabile:** per ogni parametro documentare nome, range, unità, contesto Program/OS/layer/algoritmo, valore, side effects, dipendenze, provenienza della prova e confidenza. Un valore PC2 non si trasforma automaticamente in un valore PC1X.
5. **Program sicuro:** serializzare e validare solo parametri dimostrati; confronto, checksum, roundtrip, backup e rollback prima di qualunque trasferimento. Nessun MIDI/SysEx in uscita o scrittura fisica senza autorizzazione specifica.
6. **Ottimizzazione sonora:** quando disponibile registrazione della PC1X e riferimento legittimo, confrontare e migliorare il timbro reale e l'espressività. L'analisi audio esterna non deve diventare un generatore sonoro sostitutivo.
7. **Consegna:** nome/descrizione del suono, ricetta riproducibile, impostazioni PC1X, limiti, prove e, dove verificato, Program caricabile e recuperabile.

## Priorità vincolanti

**P0 — motore e possibilità reali:** risorse, Sound ROM, keymap, Program, layer, DSP, effetti e limiti. Rispondere a «quali parametri profondi sono veramente controllabili e installabili?».

**P1 — mappa dei parametri:** decodifica, scala, bit, offset, range, algoritmo, effetti collaterali, test A/B e rollback; distinguere `DOCUMENTED_PC1X`, `EDITOR_PC2`, `STAT_PC2`, `DEVICE_PC1X`, `SYNTHETIC` e `INFERRED`.

**P2 — motore di progettazione e ricette:** tradurre riferimenti variabili in una strategia sonora fattibile, senza inventare accesso a controlli sconosciuti.

**P3 — editor tablet/serializer:** creare, salvare, confrontare e installare Program **solo** quando esistono prove e consenso, senza sacrificare la sicurezza hardware.

**P4 — qualità musicale:** prove reali e ripetibili su molte famiglie timbriche, da lead a pad, piano, organo, basso, corde e timbri ibridi.

## Stato e regole scientifiche

L'atlante v0.14 contiene **56 campi candidati**, ma la allowlist di editing Android generale è **0/56**. Due byte furono modificati in un singolo Solar Lead OS 1.01 secondo report di hardware, senza convalida sonora universale; OS 2.02 non è verificato. Non vendere come editor completo l'attuale parser/read-only e non scambiare una build verde per un suono reale dimostrato.

Niente flash, patch firmware, invio MIDI/SysEx, prove sulla PC1X fisica o scrittura Program senza consenso specifico. Non caricare su Git audio commerciale protetto, ROM, firmware, dump proprietari o file SysEx privati. Le prove offline su PC2 sono ricerca, non convalida PC1X.

**Definition of Done:** da richieste sonore **arbitrarie** il sistema produce Program/ricette basati su risorse interne PC1X, riproducibili e confrontabili musicalmente, ammettendo limiti e impossibilità, e trasferibili in modo sicuro quando l'hardware lo dimostra.

[Due code separate](../coordination/DUAL-QUEUE-RULES.md) · [Coda PC1X Next](../coordination/queue.json) · [Coda coordinatore](../coordination/coordinator-queue.json) · [Requisiti Android](android-tablet-target.md)
