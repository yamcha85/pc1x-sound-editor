# Handoff tra agente firmware (offline) e agente PC1X (hardware)

**Nuovo corpus PC1X Next (OS dichiarato 1.01):** [resoconto tecnico con SHA-256 e rollback](pc1x-next-os101-direct-observations.md) e [evidenza JSON strutturata](../evidence/pc1x-next-os101-solar-lead.json). Sono testimonianze dell'agente hardware; i dump raw NON sono in questo repository. Non richiedere di rifare i test già conclusi senza una ragione tecnica.

**Responsabilità diverse:** questo repository studia firmware, soundware, SysEx e strutture dei Program senza accedere alla tastiera. Un altro agente acquisirà eventuali dump reali e verificherà la compatibilità effettiva.

## Handoff v0.11: relativo 227 è Clipping-related sotto LOWPASS, ma `01` resta ambiguo

PC1X Next su **Solar Lead / Natural ON** ha isolato Clipping **Medium=`05` / None=`06`** nel byte relativo **227** del layer; il test `A1→D→E` è completamente reversibile, **E=A1 byte-identico** sul file PC2 normalizzato. Lo stesso relativo **227** passa **`05→01`** quando si seleziona **NOTCH FILTER** e si salva F; il selettore DSP1 relativo **183** passa **`02→04`** e la scelta NOTCH persiste dopo riapertura. La precedente BANDPASS corrisponde a DSP1 `03` da test separato.

**Non inventare una etichetta per `227=01`**: il vecchio C mostrava LOWPASS + Clipping Medium con `01`, mentre il F non riporta il valore Clipping visibile. Le etichette di Clipping 05/06 sono solo per il test con LOWPASS DSP1=02. Nei 293 layer PC2 GM ufficiali 183/227 formano **79 coppie distinte**, e non è possibile assegnare significato solo per frequenza.

Offset candidati OS dichiarato 1.01 primo layer: **473** (DSP1) e **517** (Clipping-related), non testati su PC1X reale e non garantiti su OS 2.02. Dopo v0.11 si chieda **l'etichetta e una variazione isolata Clipping con NOTCH già selezionato**, invece di ulteriori test hardware o duplicazione del banco GM.

[Rapporto DSP1/Clipping](pc2-manager-dsp1-clipping-notch-2026-11-14.md) · [Atlante v0.11](../schemas/pc1x-layer-field-atlas-v0.11.json).

## Nuovo handoff DSP1 A/B persistente e byte227 non assegnato (13/11/2026)

Il nuovo README PC1X Next ha superato il precedente blocco dei salvataggi: `A0=A1` su tutto il file normalizzato da 82752 byte, quindi DSP1 **2POLE LOWPASS `02` → BANDPASS FILT `03`** con **una sola differenza** al relativo 183 / PC2 body 377 / offset file 50751 e riapertura di B su BANDPASS. La posizione OS dichiarato PC1X 1.01 candidata nel primo layer è **473**, **non** verificata con DEVICE_PC1X. Il backend 2.02 rimane non provato compatibile.

**Importante:** C riapre 2POLE LOWPASS + Clipping Medium, ma **non è uguale a A1**: residuo relativo **227 `05→01`**, funzione sconosciuta; non chiamarlo Clipping senza test di un solo controllo. La priorità ora è **partire da A1 stabile e variare soltanto Clipping Medium→None**, salvare e riaprire, diff all-byte, tornare a Medium e confrontare l'intero file. Dopo, isolare una terza scelta DSP1 con prova reversibile. I campioni A/B/C appartengono a una nuova baseline normalizzata, non al vecchio corpo `manual-off.body`. Nessun test/flash PC1X.

[Rapporto A/B/C DSP1](pc2-manager-dsp1-ab-c-2026-11-13.md) · [Atlante v0.10](../schemas/pc1x-layer-field-atlas-v0.10.json).

## Blocco DSP GUI di PC2 Manager: la funzione si può selezionare, non ancora salvarla con prova A/B

In **PC2 Manager 1.1** è stato osservato nell'editor **Solar Lead / Internal.pc2** il menu che permette la scelta **2POLE LOWPASS → BANDPASS FILT**. Perciò la restrizione della funzione assegnata nel manuale dell'editor **sul pannello PC2** non va applicata automaticamente al software Manager. Tuttavia le copie A/B riportate non isolano byte: copie iniziali identiche, un salvataggio successivo normalizzato, e ritorno all'algoritmo originale con **Clipping None invece di Medium**. **Nessuna mappa DSP dai file correnti.**

La porta MIDI fittizia scarta l'output e non rende disponibili i SysEx in ingresso; `GMRAM.mid` non è apribile come `.pc2` o file import `.krz/.k25/.k26`. Le otto finestre GM sono già verificate, non richiedere nuovi dump. **Adesso solo esperimento A/B/C con copia di Internal.pc2 e salvataggio A0/A1 normalizzato, B BANDPASS persistente, C ritorno integrale della funzione e di Clipping Medium.** Se non si ottengono file e stato riproducibili, documentare l'ostacolo e fermarsi. Nessun PC1X reale.

[Protocollo A/B/C dettagliato](pc2-manager-dsp-gui-ab-protocol-2026-11-13.md) · [Evidenza contesto GUI](../evidence/pc2-manager-dsp-gui-persistence-blocker-2026-11-13.json).

## Nuovo rapporto DSP: otto Program/layer GM verificati senza immagini UI

L'altro agente ha fornito 8 finestre PC2 GM di 34 byte per 7 Program distinti. La pipeline indipendente [Actions 43513457497](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43513457497) ha confermato **8/8** finestre, tutti i 7 frame/body SHA-256 e l'hash del ZIP di origine. Non servono più hash o esadecimali per questa serie.

**Manca il dato decisivo:** PC2 Manager 1.1 consente o meno la sostituzione di una funzione DSP? Per ciascuno degli stessi 8 Program/layer aprire l'interfaccia e registrare **etichette di funzione e parametri DSP1/DSP2** con screenshot, senza cambiare i byte né usare PC1X fisico. I due byte **183/199** sono ancora solo una categoria di possibili discriminanti, non algoritmi confermati. [Rapporto integrità otto casi](pc2-dsp-eight-window-handoff-2026-11-13.md).

## Nuovo handoff ricerca DSP (13/11/2026): etichette funzioni dei Program di fabbrica

La nuova indagine STAT_PC2 sui **293 layer PC2 GM** ha trovato marcatori costanti a offset relativi **182=`50`**, **198=`51`**, **214=`52`**, e byte di classificazione possibili **183 (19 codici distinti)** e **199 (13 codici)**. Non sono ancora identificativi di algoritmo confermati.

Il manuale PC2 ufficiale (pp. 4-10 e 5-2) afferma che l'editor **integrato nel pannello** permette la modifica dei parametri DSP ma non la sostituzione delle funzioni DSP assegnate. Non estendere questa limitazione senza prova a **PC2 Manager 1.1**, ma controllare per prima cosa se il software offre una scelta diretta. Se non è consentita, usare la [shortlist di Program GM reali](pc2-dsp-structural-records-2026-11-13.md): registrare senza cambiare Program i nomi DSP per layer e collegarli ai codici dei byte relativi 183/199. Non introdurre correzioni `+96` su corpi estratti con baseline diverse.

Nessuna scrittura, dump/echo o prova audio PC1X necessaria. La priorità è provare se i raw 183/199 correlino alle etichette funzioni del PC2 oppure a qualcosa di diverso.

## Handoff Source 2 (13/11/2026): completati i tre quartetti in PC2 Manager

PC1X Next ha isolato **12 controlli** in PC2 Manager su Solar Lead Natural OFF: Depth **selettore sorgente**, Min Depth, Max Depth, Source 2 in Pitch, Filter 2POLE LOWPASS DSP1 e Amp FINAL AMP. **36 cambi a byte singolo e 12 reset**, tutti con lo stesso baseline PC2 (nessun riferimento intermedio). Candidati OS dichiarato 1.01 del primo layer: **Pitch 464–467**, **Filter 480–483**, **Amp 512–515**; gli altri layer si ricavano con stride232. Non attribuire la semantica di Source1 Depth numerica alla voce Source2 chiamata Depth.

Scale PC2 diverse per pagina (Pitch Min `01`=1 ct, Filter Min `01`=2 ct, Amp Min `01`=1 dB); Pitch Max `2E`=110 ct è incompatibile con estensione lineare dei campioni bassi. In **293 layer PC2 GM**: Pitch Source2 LFO1 `72` in **171**, Filter Source2 `00` in **221**, Amp Source2 `00` in **142**, con alcuni altri campi nonzero anche se Source2 è zero. **Nessun DEVICE_PC1X** per questi dodici campi; layer4 Amp relativi 222–225 non direttamente confrontati nel precedente segmento da 206 byte. OS 2.02 non verificato.

[Rapporto completo](pc1x-source2-pitch-filter-amp-handoff-2026-11-13.md) · [Schema v0.9](../schemas/pc1x-layer-field-atlas-v0.9.json) · [Evidenza JSON](../evidence/pc1x-next-source2-pitch-filter-amp-2026-11-13.json).

## Handoff: Source1/Depth/FUN1, primo routing di modulazione PC2

Nuovo esperimento **EDITOR_PC2** di PC1X Next (Solar Lead, Natural OFF): **27 modifiche isolate e nove reset** sui campi FUN 1 Function/Input a/Input b (**PC1X layer1 candidati 329–331**), Pitch Source1/Depth (**462–463**), Filter Source1/Depth (**478–479**), Amp Source1/Depth (**510–511**). Nessuna prova MIDI o audio su PC1X reale. Nel quarto layer, Amp relativo 220–221 si trova **oltre i 206 byte del quarto layer confrontati** in precedenza: tali offset sono soltanto proiettati dallo stride.

Filter Source1=`LFO1` usa raw `72` nel byte PC2 estratto 382; la **Depth numerica** sta nel byte 383; la destinazione è la **pagina editor Frequency / 2POLE LOWPASS DSP1**, **non** un ID binario universale isolato. Il riferimento per le varianti Filter Depth è il corpo intermedio **LFO1 selezionato**, SHA-256 `dd5d8850a9330cf715c66f6e8262b7ab969b0667334b28f746ecd9f7fdd11086`, con un byte cambiato rispetto all'intermedio, ma due rispetto all'originale ENV2. **Source 2 Depth** è un **selettore di sorgente**, non lo stesso controllo di intensità numerica Source 1.

**STAT_PC2**: nei 293 layer GM indipendenti, soltanto **3** presentano Filter Source1 `72` (LFO1) e Depth `E9` / `30`, non convertiti in cents con i campioni attuali. Non presentare questo risultato come verifica di compatibilità sonora PC1X. OS 2.02 non provato.

[Rapporto](pc1x-modulation-routing-handoff-2026-11-13.md) · [Atlante v0.8](../schemas/pc1x-layer-field-atlas-v0.8.json) · [Evidenza JSON](../evidence/pc1x-next-modulation-routing-2026-11-13.json).

## Nuovo handoff LFO1/LFO2, solo editor PC2

PC1X Next ha eseguito **30 modifiche isolate, 10 reset accettati** in PC2 Manager 1.1 su Solar Lead Natural OFF. Un primo reset LFO2 Phase non identico (`03` anziché `00`) è stato escluso e sostituito da una nuova prova riuscita. I campi sono LFO1 **relativi 48–52**, candidato PC1X layer1 **338–342**; LFO2 **relativi 56–60**, candidato PC1X **346–350**.

Rate Control, Min Rate, Max Rate, Phase, Shape occupano ciascuno un byte nel campione editor PC2. Phase=0/90/180/270° corrisponde a codici 00/01/02/03; il rate mostra due formule locali Hz che **non sono un codec completo**. Le destinazioni di modulazione, Depth/Sync e i breakpoint della frequenza restano **aperti**.

**STAT_PC2 indipendente:** 293 layer PC2 GM profilati, 245 con LFO2 Rate Control/Max Rate entrambi zero. **DEVICE_PC1X:** nessuna scrittura/eco né test audio dei nuovi campi, e nessuna verifica OS 2.02. Non richiedere di ripetere i 30 campioni.

[Rapporto LFO](pc1x-lfo1-lfo2-handoff-2026-11-13.md) · [Schema v0.7](../schemas/pc1x-layer-field-atlas-v0.7.json) · [Evidenza JSON](../evidence/pc1x-next-lfo1-lfo2-2026-11-13.json).

## Handoff Ampenv Loop/Count (13/11/2026)

Un'altra serie di esperimenti **EDITOR_PC2**, solo PC2 Manager/Wine, ha identificato il campo relativo **103** del layer (PC2 estratto **297**, candidato PC1X **393**) come **un byte unico** per Loop e il relativo contatore. Selettore Loop: `00/01/02/03/05/06/07` con maschera `07` e significato `04` sconosciuto; Count Inf/1x/2x/3x: `00/08/10/18`. Prova combinata **Seg3F + 2x → 13**, un solo byte modificato. Verifica locale riferita di **13 campioni**, inclusi **3 reset**, senza pubblicare i corpi o manifest.

STAT_PC2 indipendente: nei **293 layer GM PC2** il byte è **00 in tutti i record**, quindi **non esiste un confronto con altri valori nel banco ufficiale**. La PC1X OS 1.01 non ha eseguito prove su questi bit. Il byte PC1X candidato **406** resta ignoto.

[Rapporto Loop](pc1x-ampenv-loop-2026-11-13.md) · [Schema v0.6](../schemas/pc1x-layer-field-atlas-v0.6.json) · [Evidenza JSON](../evidence/pc1x-next-ampenv-loop-2026-11-13.json).

## Aggiornamento Ampenv: 13 campi e 39 prove nell'editor PC2

PC1X Next ha consegnato un rapporto **PC2 Manager / Solar Lead / Natural OFF** con 13 campi Ampenv isolati, tre cambi di un byte ciascuno, 39 screenshot e nove reset validati localmente. I campi relativi **104–115 e 117** si allineano ai candidati PC1X OS 1.01 **394–405 e 407**. Il byte relativo **116** (PC1X **406**) è ancora ignoto: non chiamarlo *Release 3 level*. Nessun Sustain esplicito, Loop non analizzato.

I byte-level percentuali campionati coincidono numericamente con il display; i byte-tempo positivi campionati seguono `0.02*(byte-3)` secondi, ma il codice `00` è visualizzato `0.000 s` e `01–03` non sono stati verificati. Non dedurre tempi generali né comportamento audio PC1X. `Env Control Adjust` mantiene significato separato e aveva Natural ON.

Nessuna nuova scrittura è stata fatta sul PC1X: **EDITOR_PC2 + allineamento del backup PC1X**, non prova DEVICE_PC1X degli inviluppi. I dump proprietari e i 39 corpi editor restano locali.

[Rapporto tecnico](pc1x-ampenv-segments-2026-11-13.md) · [Atlante v0.5](../schemas/pc1x-layer-field-atlas-v0.5.json) · [Evidenza JSON](../evidence/pc1x-next-ampenv-full-segments-2026-11-13.json).

## Nuovo handoff: inviluppo ampiezza (nessun test PC1X necessario per registrare i dati)

PC1X Next ha fornito un resoconto di **12 esperimenti di modifica isolata in PC2 Manager** sui campi `Ampenv` (durate di Attack 1 e Release 1) e `Env Control` (moltiplicatori Attack/Release Adjust). Natural ON/OFF è un campo distinto. I dati suggeriscono i cinque **offset candidati del primo layer PC1X OS 1.01**: **362, 363, 372, 395, 403** (relativi 72, 73, 82, 105, 113).

Per gli otto valori testati di Attack 1 e Release 1, la visualizzazione del PC2 Manager segue `0.02*(byte-3)` secondi; **non** applicare questa formula agli Adjust (moltiplicatori di velocità, non secondi) né a valori non testati. Le modifiche ai segmenti sono state isolate **con Natural OFF**; quelle agli Adjust con **Natural ON**.

Il confronto binario riferito dall'agente hardware fra base PC2 Manager estratta **194** e base PC1X **290** ha coperto **902 byte** (232/232/232/206) con soltanto due differenze nel primo layer, relative **158–159** (seconda keymap). È una forte evidenza di compatibilità dei layout in quel confronto, **non una verifica di installazione dei cinque nuovi parametri sulla tastiera**. Non richiedere nuovamente i tre dump già validati.

[Rapporto completo](pc1x-amplitude-envelope-handoff-2026-11-13.md) · [Schema v0.4](../schemas/pc1x-layer-field-atlas-v0.4.json) · [Evidenze](../evidence/pc1x-next-amp-envelope-2026-11-13.json).

## Nuovo handoff editor PC2: octave filter e bit stereo 0x20

La ricerca ha ricevuto nuovi risultati **EDITOR_PC2**, non nuovi test sulla tastiera:

- **Filter Coarse** Solar Lead PC2: C2/E8(−24), C3/F4(−12), C4/00(0), C5/0C(+12), campioni compatibili con distanza in semitoni rispetto a C4. Offset estratto editor PC2 **378**, candidato PC1X **474**; descrittore 16 byte varia solo al byte 3. Hz e scala PC1X non misurati.
- **Keymap A/B** nel Program PC2 Stereo Grand: A originale *Piano mp Left* ID 5, B originale *Piano mp Right* ID 6; modifiche isolate ai candidati PC1X **453** e **449**. Le etichette dei campioni non identificano l'uscita fisica.
- **Stereo ON** nel PC2: unico bit modificato **0x20** al relativo **7** del layer, candidati PC1X **297/529/761/993**. Due esperimenti editor: 02→22 (layer 1), 06→26 (layer 3).
- **STAT_PC2 indipendente:** su 293 layer, 17 hanno il bit 0x20 ON e nessuno di essi ha B=0/999; fra 276 OFF, 34 hanno B diversa da 0/999. Non confondere il valore B con il bit di abilitazione.
- **DEVICE_PC1X:** nel backup OS 1.01 B al primo layer 448–449 = 00 00 (lettura offline del collaboratore). Nessun test di modifica/eco di B o di Stereo. I test già conclusi 453/474 non devono essere ripetuti.

[Resoconto consolidato](pc1x-filter-stereo-handoff-2026-11-13.md) · [Atlante v0.3](../schemas/pc1x-layer-field-atlas-v0.3.json) · [Nuova evidenza JSON](../evidence/pc1x-next-filter-stereo-followup-2026-11-13.json).

## Aggiornamento PC1X Next: tre categorie di prova

Il validatore [validate_pc1x_next_os101.py](../tools/validate_pc1x_next_os101.py) è stato eseguito **con successo dal collaboratore sui tre dump reali locali**. SHA-256, checksum e differenze isolate 453/474 coincidono; **i .syx non sono stati pubblicati** e questo agente di ricerca non li ha ispezionati.

- **STAT_PC2:** distribuzioni di byte del corpus PC2 (293 layer).
- **EDITOR_PC2:** la variazione isolata **Filter Coarse C3→C4** produce un unico byte modificato corrispondente a **474**; due selettori keymap distinti modificano **448–449** e **452–453**. Il descrittore originale da **16 byte** corrisponde al dump PC1X secondo il collaboratore.
- **DEVICE_PC1X:** il PC1X con **OS indicato 1.01** ha restituito fedelmente le modifiche **453** e **474**, con rollback. **448–449 non è stato testato sul PC1X**.

Il secondo campo keymap appare in PC2 spesso come **999 Silence (186/293)** o **0 (56/293)**. Non assegnare per ora Left/Right né un flag stereo. Non interpretare C3/C4 o F4/00 come frequenze o intervalli numerici PC1X.

[Atlante aggiornato](pc1x-layer-field-atlas.md) · [Schema machine-readable v0.2](../schemas/pc1x-layer-field-atlas-v0.2.json) · [Metadati delle nuove prove](../evidence/pc1x-next-cross-editor-2026-11-13.json).

## Stato delle evidenze da trasferire

| Campo | Stato | Note |
|---|---|---|
| Pacchetto OS 2.02 contiene Preset Objects | **Confermato dal README ufficiale** | Sono combinati con l'Operating System |
| Segmenti SysEx e loro lunghezza | **Misurati** | 35 data frame, 31 distinti |
| Decodifica MSB-first 7→8 bit | **Ipotesi** | 65.536 byte per frame, 5 bit residui da spiegare |
| Program PC2 ricostruiti (138) | **Framing/packing verificati offline** | 128 form=1 (7bit MSB), 10 form=0 (nibble), dimensioni esatte |
| Record per layer PC2 da 232 byte | **Ipotesi forte** | Tutti i 128 Program GM rispettano `290 + 232×N`; 293 record ipotizzati |
| Checksum finale PC2 | **Verificato su 138/138 Program** | `sum(encoded MIDI data)&0x7F`, non include l'header |
| Program reale PC1X OS 1.01 | **Osservato e restituito secondo agente hardware** | 1.419 SysEx / 1.218 decoded = 290+4×232, MSB-first e xsum, tre hash disponibili |
| Differenze isolate su PC1X | **Attestate per byte 453 e 474** | Ritorno identico e rollback; funzioni musicali non confermate |
| Compatibilità Program OS 2.02 | **Non verificata** | Non confondere User Program SysEx con il trasporto firmware aggiornabile |
| Campi profondi serializzabili | **Prova limitata su OS 1.01** | Byte 453/474 modificati e riesportati; non è provata la semantica filtro/keymap né il comportamento di oscillatori/envelope |
| Trasferimento di Program PC2 → PC1X | **Non verificato** | Il manuale cita trasferimento di oggetti verso altri modelli compatibili, non garantisce equivalenza |
| Nuove waveform via SysEx standard | **Non dimostrato** | Le ROM campioni sono risorse separate |

## Risultati già acquisiti (non ripetere inutilmente)

- Bank 1 User 001 / Solar Lead, OS indicato 1.01, Device ID 0;
- SHA-256 backup 44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893;
- SHA-256 variante 453: e0e5e021e428c035a88b80452d1b9d3b2172923d89e2c85a313db030800c1626;
- SHA-256 variante 474: ee43422a839917bbbc5a23136abfb0901e26998fb19ab54f7097e66ad8ec6566.

Questi hash **non sono stati confrontati con i file reali qui**. Per una verifica offline il validatore locale è [validate_pc1x_next_os101.py](../tools/validate_pc1x_next_os101.py). Il resto dei 11 offset/13 coppie non è stato trasmesso e non va inferito.

## Correlazione indipendente con dati PC2

Fra i 293 layer candidati ricostruiti da Program PC2 ufficiali, i valori PC1X Next sono presenti ai relativi offset **163** e **184**. La coppia **174/F4** compare nel primo layer di *5th Saw Wave* (un solo caso su 293). È una pista di confronto concreta, **non** la prova che si tratti di keymap e filtro o che i due Program siano compatibili. [Risultato e metodologia](pc1x-next-os101-direct-observations.md#correlazione-indipendente-nel-corpus-pc2).

## Atlante aggiornato dei campi

Dalla correlazione offline su 293 layer PC2, il campo relativo **162–163** corrisponde con elevata probabilità a un ID keymap **a 16 bit big-endian**, con esempi documentati tra cui 174/177 (sawtooth) e 999 (Silence). Sul PC1X Next OS 1.01 il byte **453** è stato modificato/riottenuto; il byte alto **452** non è stato controllato qui. Il candidato byte filtro **474** rimane privo di semantica confermata. Nelle statistiche PC2 il relativo 182 è **0x50** in tutti i 293 layer, il 183 è un campo da 19 valori e il 184 un campo da 88 valori (184 = offset assoluto 474 sul primo layer). Questa è una pista di formato, non prova del significato DSP.

- [Atlante tecnico per lettura umana](pc1x-layer-field-atlas.md)
- [Contratto JSON solo ricerca per l'agente installatore](../schemas/pc1x-layer-field-atlas-v0.2.json)
- [Lettore offline che non trasmette MIDI](../tools/inspect_pc1x_program_layers.py)

Tutti i campi sono segnati come **research-only**; non autorizzano scritture arbitrarie sul dispositivo.

## Se l'agente hardware produce dump

Usare **soltanto copie di uno slot User Program di prova** e backup già acquisiti dall'agente responsabile.

Fornire al repository di ricerca:
1. due **file SysEx ricevuti dal PC1X** con un solo parametro modificato fra i due;
2. tipo di oggetto, banco/slot, versione OS, Device ID e nome controllore modificato (senza identificativi personali);
3. valori prima e dopo, nome del Program e presenza della ROM Classic Keys;
4. il test di import separato, solo dopo il superamento del roundtrip byte-identico e la conferma della checksum;
5. eventuale diagnostica di esito dal PC1X.

Il reverse engineering dovrà verificare il protocollo senza ricopiare ciecamente i file PC2. Lo script [diff_program_sysex.py](../tools/diff_program_sysex.py) opera su file già acquisiti e **non trasmette niente**.

## Vincolo di sicurezza inter-agente

L'agente di ricerca **non** può segnare un oggetto come \`validated_program_sysex\` finché non sono dimostrati: formato Program PC1X, mapping esatto dei parametri, checksum, ricostruzione byte-identica, import in uno slot di prova e dipendenze ROM soddisfatte. È vietato interpretare un aggiornamento Boot Block/FlashROM come un normale Program SysEx.

Nuova analisi sulle periodicità: [82 posizioni candidate non dimostrate nel firmware PC1X](pc1x-232-periodicity-research.md). Milestone precedente: [checksum e roundtrip PC2, integrità flash PC1X](sysex-checksum-and-flash-milestone-2026-11-13.md). Ulteriori dettagli: [rapporto dei Program PC2 decodificati](pc2-object-codec-and-layer-analysis.md), [rapporto firmware PC1X](offline-research-2026-11-13.md) e [sound recipe schema](../schemas/sound-recipe-schema.json).
