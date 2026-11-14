# Atlante dei campi Program — keymap e candidato filtro

**Stato: 14 novembre 2026 — atlante v0.13 (55 campi candidati).** Incrocia dati PC2 ufficiali verificati offline e risultati riferiti da PC1X Next. Il collaboratore **ha eseguito con successo il nostro validatore sui tre dump reali PC1X OS 1.01**, controllando hash, checksum e differenze ai byte 453 e 474. I file .syx restano locali: **questo repository non li ha verificati direttamente**. La versione OS 2.02 rimane separata. **Nessun Program è dichiarato pronto all'installazione.**

## Nuovo: selettore DSP2 e quarta funzione DSP1 (v0.13, 14/11/2026)

In **PC2 Manager 1.1, Solar Lead, Natural ON**, la scelta DSP2 in **Algorithm 2** è stata correlata al byte relativo **199**: **SHAPER `13` → DIST `14`** con un solo byte differente, riapertura persistente e reset completo solo dopo ripristino manuale Clipping. Offset primo layer PC1X OS1.01 **489 candidato**, non confermato su PC1X fisica. In Algorithm 1 è stata osservata una quarta funzione DSP1 **PARA MID `33`** al relativo **183**, con variazione contestuale di rel227 `05→00`. Il bit `0x04` di rel227 resta sconosciuto. 

**55 campi candidati nell'atlante v0.13**, nessuna verifica audio/del nuovo DSP sulla PC1X e nessuna conversione universale. Il materiale binario PC2 è locale al collaboratore e non ispezionabile direttamente qui: i confronti sono attestati dai manifest. Vedi [review](agent-review-2026-11-14.md) e [atlante JSON](../schemas/pc1x-layer-field-atlas-v0.13.json).

## DSP1/Clipping: tre funzioni campionate e campo relativo 227 (v0.11)

**EDITOR_PC2 (Solar Lead, Natural ON, riferimento A1):** la modifica isolata **Clipping Medium→None** sotto DSP1 **2POLE LOWPASS=`02`** cambia soltanto il relativo **227 `05→06`**, PC2 body **421**, file normalizzato **50795**, PC1X primo layer **517 candidato**. Ritornando a Medium si ottiene E con **`06→05`** ed **E è byte-identico ad A1**. La nuova scelta **NOTCH FILTER=`04`** (relativo DSP1 **183**, PC1X candidato **473**) è persistita dopo riapertura F ma ha cambiato **due byte** da A1: DSP1 **183 `02→04`** e Clipping-related **227 `05→01`**. Con BANDPASS `03` precedentemente avevamo osservato un cambio di un solo byte. Tre codici DSP1 in PC2 Manager: **02=2POLE LOWPASS, 03=BANDPASS FILT, 04=NOTCH FILTER**.

**Il `227=`01` non ha ancora un'etichetta Clipping verificata:** il vecchio C aveva Lowpass e mostrava Medium pur con raw01; nel nuovo F con Notch non è stato riferito quale Clipping apparisse. Le etichette **05/06** valgono solo per i **due campioni isolati** in uno specifico contesto lowpass. Il byte 227 è quindi **correlato al Clipping**, non una sua codifica universale. Natural ON è lo stato della nuova baseline; non fondere con i test precedenti Natural OFF senza verificarne la corrispondenza.

**STAT_PC2 indipendente:** su **293 layer GM**, ci sono **19 codici DSP1, 15 codici del 227 e 79 coppie distinte**. Dei **103 layer con DSP1=`02`**, **9** hanno il byte 227 `01`, **0** hanno `05` e **5** hanno `06`. Dei **17** layer con DSP1=`03`, **13** hanno `227=05`; dei **14** con DSP1=`04`, **6** hanno `227=01`. Nessuna frequenza dimostra etichetta, comportamento DSP o compatibilità PC1X.

**DEVICE_PC1X:** nessun test fisico su DSP1/Clipping, firmware OS 2.02 non confrontato. Ora l'atlante v0.11 conta **54 campi candidati**. Relative 227 nel quarto layer supera i 206 byte precedentemente confrontati direttamente.

[Rapporto completo](pc2-manager-dsp1-clipping-notch-2026-11-14.md) · [Atlante JSON v0.11](../schemas/pc1x-layer-field-atlas-v0.11.json) · [Inspector attuale](../tools/inspect_dsp1_clipping_v011.py) · [Profilazione di correlazione](../tools/profile_pc2_dsp1_clipping_pairs.py).

## DSP1 Function: un byte confermato nell'editor PC2 (v0.10)

**EDITOR_PC2 (Solar Lead, PC2 Manager 1.1):** riferimento normalizzato **A0=A1** di 82752 byte; cambio DSP1 da **2POLE LOWPASS** a **BANDPASS FILT**, salvataggio e riapertura B. **A1→B differisce in un solo byte**: offset relativo layer **183**, corpo estratto PC2 **377**, file normalizzato **50751**, valore **`02→03`**. La corrispondenza campionata è **`02=2POLE LOWPASS`**, **`03=BANDPASS FILT`** nel contesto studiato. Primo layer PC1X OS dichiarato 1.01 candidato **473**, layer successivi 705, 937, 1169 per stride232. Non sono offset DSP testati sul PC1X reale.

**C non è un rollback binario valido:** l'editor mostra di nuovo 2POLE LOWPASS e Clipping Medium, ma `A1→C` presenta ancora il byte relativo **227 `05→01`** (corpo PC2 421, file 50795); semantica **sconosciuta**, non denominare Clipping. Amp e altri campi non hanno qui significato provato. Nel quarto layer il relativo 227 cade fuori dai 206 byte del precedente confronto diretto.

**STAT_PC2:** il banco ufficiale ha **19 codici diversi** al relativo 183, ma solo due hanno una corrispondenza editor osservata. Il relativo **199** resta un possibile campo di un secondo blocco, senza corrispondenza GUI provata. Program `A1` corpo SHA `4a72cf...` non va equiparato al precedente `manual-off.body` SHA `397633...` senza confronto binario.

**DEVICE_PC1X:** nessuna prova di DSP1 né compatibilità OS 2.02. I file `.pc2` e gli screenshot restano sul computer di PC1X Next: i valori nel registro sono attestazioni locali, non digest ricalcolati da questo repository. Questa scoperta aggiunge **una voce**, portando l'atlante a **53 campi**.

[Rapporto A/B/C DSP1](pc2-manager-dsp1-ab-c-2026-11-13.md) · [Schema v0.10](../schemas/pc1x-layer-field-atlas-v0.10.json) · [Lettore offline](../tools/inspect_dsp1_function.py).

## Source 2: quartetti Depth selector, Min, Max e Source 2 (v0.9)

**EDITOR_PC2:** nuovo handoff PC1X Next su Solar Lead, layer 1, Natural OFF, con **12 controlli isolati × 3 varianti = 36 modifiche a byte singolo**, più **12 ripristini esatti** riferiti. Nessun riferimento intermedio necessario, anche quando Amp Source2 era OFF. Riferimento identico a `manual-off.body` SHA-256 `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`. Nessun test audio o scrittura PC1X.

| Blocco | Depth selector | Min Depth | Max Depth | Source 2 |
|---|---:|---:|---:|---:|
| Pitch, relativi 174–177 | **464** | **465** | **466** | **467** |
| Filter 2POLE LOWPASS DSP1, relativi 190–193 | **480** | **481** | **482** | **483** |
| Amp FINAL AMP, relativi 222–225 | **512** | **513** | **514** | **515** |

Gli offset riportati sono **candidati PC1X primo layer**. Il campo **Depth nella riga Source 2 è un selettore di sorgente**, non la Depth **numerica** della Source 1 precedentemente isolata. Ordine su disco: **Depth selector → Min → Max → Source2**. Le sorgenti campionate condividono alcuni codici: FUN1 `70`, LFO1 `72`, MWheel `01`; la tabella completa non è provata.

**Scale di misura:** Pitch Min `01` = 1 ct, Filter Min `01` = 2 ct, Amp Min `01` = 1 dB. Pitch Max `23`=50 ct, `24`=55 ct, `27`=70 ct e `2E`=110 ct: **l'ultimo punto rompe l'extrapolazione +5 ct per byte**, che avrebbe previsto 105 ct. Conserviamo il dato originale e non assumiamo linearità generale.

**STAT_PC2 indipendente:** il banco ufficiale **293 layer GM PC2** presenta **Pitch Source2 = LFO1 `72` in 171 layer**; Filter Source2 `00` in **221**, Amp Source2 `00` in **142**. Esistono **1 layer Filter e 3 Amp** con Source2 `00` ma un altro campo del quartetto non nullo: conservazione dati non significa effetto audio. I nuovi 12 campi portano a **52** le voci dell'atlante strutturato.

**Allineamento:** relativo layer PC2 194 → candidato PC1X OS dichiarato 1.01 base290 soltanto nel confronto Solar Lead. I relativi Amp 222–225 del **quarto layer** sono fuori dalla porzione precedente di 206 byte direttamente confrontata e sono proiezioni. OS 2.02 non verificato e nessun DEVICE_PC1X per questi campi.

[Rapporto Source2 completo](pc1x-source2-pitch-filter-amp-handoff-2026-11-13.md) · [Schema v0.9](../schemas/pc1x-layer-field-atlas-v0.9.json) · [Inspector offline](../tools/inspect_source2_fields.py) · [Evidenza JSON](../evidence/pc1x-next-source2-pitch-filter-amp-2026-11-13.json).

## Routing: Filter LFO1, Pitch/Amp Source1 e FUN1 (v0.8)

**EDITOR_PC2, Solar Lead / Natural OFF:** PC1X Next ha isolato **9 controlli × 3 varianti** (27 cambi di un solo byte, nove ripristini esatti riferiti) in tre blocchi Pitch, Frequency DSP1 2POLE LOWPASS, Amplification FINAL AMP e in FUN 1. Candidati del primo layer PC1X OS indicato 1.01:

| Blocco | Relativi layer | PC1X candidato layer 1 | Campi |
|---|---|---|---|
| FUN1 | 39–41 | **329–331** | Function, Input a, Input b |
| Pitch | 172–173 | **462–463** | Source 1 e Depth numerica |
| Frequency (2POLE LOWPASS DSP1) | 188–189 | **478–479** | Source 1 e Depth numerica |
| Amplification (FINAL AMP) | 220–221 | **510–511** | Source 1 e Depth numerica |

**Collegamento trovato nell'editor:** il codice `72` indica LFO1 in Filter Source 1 (byte PC2 estratto 382, candidato PC1X 478); il suo Depth numerico occupa il byte successivo 383 (candidato 479) nella pagina Frequency / 2POLE LOWPASS DSP1. L'editor associa quindi sorgente, intensità e **contesto del blocco destinazione**, ma **non è stato isolato un identificativo binario universale della destinazione né una modifica sonora PC1X**.

**Baseline corretta:** il riferimento originale aveva Filter Source 1 **ENV2 `79`**, SHA-256 `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`; il test Filter Depth ha prima selezionato LFO1 `72`, generando un riferimento intermedio SHA-256 `dd5d8850a9330cf715c66f6e8262b7ab969b0667334b28f746ecd9f7fdd11086`. Le tre varianti Depth cambiano **un byte rispetto all'intermedio** ma **due rispetto all'originale**. Non confondere Source1 Depth numerica con Source2 Depth **selettore**.

**STAT_PC2 indipendente:** nei **293 layer GM ufficiali**, Filter Source 1 ha **18 valori** e il codice LFO1 `72` compare in **3 layer**; le Depth di questi sono `E9` (due) e `30` (uno), **senza una conversione cents verificata**. FUN1 Function ha 15 valori distinti. Ulteriori frequenze e coppie non provano il funzionamento del motore. Amp Depth mostra una compatibilità signed8 soltanto sui quattro campioni `FB/FC/FF/06`; per Filter Depth i quattro campioni `D3/D4/D7/DE` non definiscono una codifica generale.

**DEVICE_PC1X:** nessun test di write/echo/audio sui nove campi. **Offset del quarto layer 1206–1207** (Amp) sono solo proiettati con lo stride, poiché la porzione confrontata del quarto layer comprendeva 206 byte e i campi Amp sono ai relativi 220/221.

[Rapporto completo](pc1x-modulation-routing-handoff-2026-11-13.md) · [Schema v0.8](../schemas/pc1x-layer-field-atlas-v0.8.json) · [Lettore offline](../tools/inspect_modulation_fields.py) · [Evidenza JSON](../evidence/pc1x-next-modulation-routing-2026-11-13.json).

## Nuovo: LFO 1 e LFO 2, dieci campi separati (v0.7)

**EDITOR_PC2:** il collaboratore PC1X Next ha isolato in Solar Lead PC2 Manager **10 controlli × 3 varianti**, con **30 differenze a byte singolo** e **10 ripristini esatti** riferiti validati localmente. Un primo reset di LFO2 Phase, con byte `03` al posto di `00`, è stato **escluso** e ripetuto correttamente; nessuna causa inventata.

| Controllo | Relativo layer LFO1 | PC1X layer 1 candidato | Relativo LFO2 | PC1X layer 1 candidato |
|---|---:|---:|---:|---:|
| Rate Control | 48 | **338** | 56 | **346** |
| Min Rate | 49 | **339** | 57 | **347** |
| Max Rate | 50 | **340** | 58 | **348** |
| Phase | 51 | **341** | 59 | **349** |
| Shape | 52 | **342** | 60 | **350** |

Ogni gruppo è largo **5 byte**, con distanza di **8 byte** fra i corrispondenti controlli. Nell'editor, **Phase raw `00..03`** corrisponde ai campioni **0/90/180/270 gradi**. I dati **Hz** campionati ammettono due regole **locali**: `(byte−26)/10` in 2,00–6,90 Hz e `byte/100` in 0,00–0,11 Hz. **Non** abbiamo determinato i punti di transizione né una codifica completa. Rate Control/Shape restano tabelle parziali.

**STAT_PC2 indipendente:** su **293 layer PC2 GM**, Phase LFO1 vale `00` in **279**, Phase LFO2 in **288**. LFO2 Rate Control e Max Rate sono entrambi `00` in **245 layer**, ma esistono due eccezioni con controller `00` e Max Rate nonzero. I codici di frequenza/Shape non campionati non hanno significato determinato da queste statistiche.

**DEVICE_PC1X:** nessun controllo LFO è stato variato sulla tastiera; le coppie **338–342** e **346–350** sono candidati basati sull'allineamento *Solar Lead* di PC2 Manager con un backup PC1X OS indicato 1.01. OS 2.02 e comportamento DSP non verificati. Non è visibile una manopola Depth o Sync nel riquadro LFO studiato; non sappiamo se funzioni analoghe esistano altrove.

[Rapporto LFO completo](pc1x-lfo1-lfo2-handoff-2026-11-13.md) · [Schema JSON v0.7](../schemas/pc1x-layer-field-atlas-v0.7.json) · [Lettore offline](../tools/inspect_lfo_fields.py).

## Loop e contatore: unico byte condiviso (v0.6)

PC1X Next ha consegnato un esperimento **EDITOR_PC2** in *Solar Lead*, Natural OFF: i selettori Loop e Loop Count modificano **lo stesso byte PC2 Manager estratto 297**, relativo **103** del layer, candidato **PC1X 393**. Le posizioni omologhe nei quattro layer PC1X candidati sono **393, 625, 857, 1089**.

- **Loop selettore:** Off `00`, Seg1F `01`, Seg2F `02`, Seg3F `03`, Seg1B `05`, Seg2B `06`, Seg3B `07`. Compatibili con **maschera `0x07`**. Codice `04` non osservato, significato sconosciuto.
- **Loop Count:** Inf `00`, 1x `08`, 2x `10`, 3x `18`, coerenti con `count_code << 3` sui soli punti campionati. Campo massimo e codici ulteriori sconosciuti.
- **Prova combinata:** Seg3F + 2x produce `13`, cioè `03 | 10`. È cambiato **un solo byte** nell'intero corpo PC2; le due impostazioni condividono il campo.
- **Riproducibilità riferita:** 13 campioni inclusi tre reset byte-identici a tutti i 1.096 byte, con verifica locale del manifest e degli hash. I file binari non sono presenti qui.

**STAT_PC2 indipendente:** nei **293 layer dei 128 Program GM ufficiali** il byte relativo 103 è **`00` in tutti i 293** (238 con Natural OFF, 55 con ON). Questa distribuzione costante **non conferma i codici non nulli**: quelli restano evidenza del test nell'editor PC2. Il byte relativo **116** / candidato PC1X **406** è rimasto `00` nei 13 campioni Loop, nelle 39 varianti precedenti e in tutti i layer GM; **non ha ancora un significato assegnato**.

**DEVICE_PC1X:** nessuna modifica/eco di Loop/Count sulla PC1X; l'offset 393 è soltanto un candidato strutturale per il backup Solar Lead OS riportato 1.01. OS 2.02 non verificato.

[Rapporto completo](pc1x-ampenv-loop-2026-11-13.md) · [Schema JSON v0.6](../schemas/pc1x-layer-field-atlas-v0.6.json) · [Lettore bitfield offline](../tools/inspect_ampenv_loop.py).

## Ultima mappatura: 13 segmenti Ampenv isolati in PC2 Manager

L'altro agente ha fornito la mappa **EDITOR_PC2** di 13 parametri del layer 1 di Solar Lead, tutti studiati con **Natural OFF**, con tre variazioni isolate ciascuno. Sono stati riferiti come validati localmente **39 corpi PC2, 39 screenshot e 9 reset**, mentre il repository di ricerca ha soltanto il rapporto testuale. Non si tratta di nuovi test hardware PC1X.

| Gruppo | Controlli editor PC2 | Offset relativi al layer | Candidati PC1X OS 1.01 layer 1 |
|---|---|---|---|
| Attack 1/2/3 | 3 livelli e 3 durate | 104–109 | **394–399** |
| Decay 3 | livello, durata | 110–111 | **400–401** |
| Release 1/2 | 2 livelli e 2 durate | 112–115 | **402–405** |
| Non assegnato | nessun Release 3 level separato | **116** | **406** (non attribuito) |
| Release 3 | sola durata | 117 | **407** |

Tutti gli offset sono **zero-based** nel corpo decodificato. La posizione assoluta di un campo omologo negli altri layer è candidata da `290+layer_index*232+offset_relativo`, con `layer_index=0..3`. La traslazione +96 dal corpo estratto PC2 Manager è **specifica del confronto Solar Lead documentato**, non universale.

I **livelli** campionati coincidono numericamente con la percentuale del display. Le **durate positive** campionate seguono `0.02*(byte-3)` secondi; i codici `00` presenti in più durate mostrano `0.000 s` e richiedono una gestione speciale non spiegata, mentre `01–03` non sono stati provati. Il lettore v0.5 mostra soltanto i valori **esatti** osservati, senza interpolare.

L'editor PC2 non mostra un **Sustain** esplicito né un **Release 3 level** separato. Il campo relativo **116** non è stato attribuito. **Loop** e relativo contatore restano aperti. `Env Control / Attack/Release Adjust` non è una durata di segmento: resta documentato separatamente dalla sequenza Ampenv.

**Evidenza PC1X:** baseline Solar Lead allineata al PC2 Manager per 902 byte, con due differenze nella seconda keymap; nessuno dei 13 nuovi campi è stato variato e riesportato dalla PC1X. Compatibilità OS 2.02 sconosciuta.

[Rapporto dei 13 controlli](pc1x-ampenv-segments-2026-11-13.md) · [Evidenza JSON](../evidence/pc1x-next-ampenv-full-segments-2026-11-13.json) · [Atlante v0.5](../schemas/pc1x-layer-field-atlas-v0.5.json).

### Nuovo confronto ufficiale PC2 GM dei 13 segmenti

Su **293 layer PC2** ricostruiti indipendentemente, la posizione relativa **116** (PC1X candidato **406**) è `00` in **tutti** i record. Anche **Release 2 level** è quasi sempre zero (**290/293**); **Release 3 time** è zero in **255/293**. Tuttavia l'assenza di un controllo dedicato nell'editor rende il byte 406 ancora **non attribuito**. Le distribuzioni sono evidenze **STAT_PC2**, non dimostrazioni di funzionamento su PC1X.

[Rapporto con tutte le distribuzioni](pc1x-ampenv-segments-2026-11-13.md#risultati-della-verifica-indipendente-sui-program-pc2-ufficiali) · [Esecuzione riuscita](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43434131733).

## Nuova mappa dell'inviluppo d'ampiezza: Ampenv + Env Control

PC1X Next ha isolato in PC2 Manager **12 varianti di parametri** (più la commutazione Natural ON/OFF), in Solar Lead layer 1. Le prove di **Attack 1/Release 1** si riferiscono a un nuovo baseline con Natural OFF; quelle di **Attack/Release Adjust** si riferiscono al baseline originale Natural ON. Sono tipi di controllo diversi: **durata del segmento** contro **moltiplicatore di velocità**.

| Campo | PC2 Manager estratto, offset | Relativo layer | PC1X layer 1 candidato | Altri layer PC1X candidati |
|---|---:|---:|---:|---|
| Ampenv Natural | 266 | 72 | **362** | 594, 826, 1058 |
| Attack Adjust | 267 | 73 | **363** | 595, 827, 1059 |
| Release Adjust | 276 | 82 | **372** | 604, 836, 1068 |
| Attack 1 | 299 | 105 | **395** | 627, 859, 1091 |
| Release 1 | 307 | 113 | **403** | 635, 867, 1099 |

**Attack 1:** byte 19/1A/1E/2A → 0,44/0,46/0,54/0,78 secondi. **Release 1:** 20/21/25/31 → 0,58/0,60/0,68/0,92 secondi. I punti osservati nell'editor PC2 sono coerenti con `secondi = 0,02 × (byte − 3)`, **solo nell'intervallo campionato**. I moltiplicatori invece non seguono una progressione lineare (Attack Adjust E6→0,090×; E7→0,100×; F1→0,250×; FD→0,730×; Release Adjust 0E→3,600×; 0D→3,300×; 08→2,000×; 01→1,100×).

**Confronto di layout riferito dal collaboratore:** PC2 Manager estratto 1.096 byte, base layer 194, vs PC1X backup decodificato 1.218 byte, base layer 290. Sono stati confrontati 232+232+232+206 = **902 byte**, con **soli due byte di differenza al relativo 158–159 del layer 1**: dunque il confronto riferito implica 900 byte coincidenti. L'allineamento **+96 non va generalizzato** ad altri tipi di file o Program.

**Stato evidenza:** EDITOR_PC2 + confronto di byte con backup PC1X (dati originali non disponibili qui). **Nessun invio, eco o misura audio PC1X sui cinque campi**. Non dichiarare un inviluppo ADSR completo né convertire arbitrariamente i byte in secondi fuori dalle otto osservazioni.

[Dettaglio e hash di riferimento](pc1x-amplitude-envelope-handoff-2026-11-13.md) · [Registro JSON](../evidence/pc1x-next-amp-envelope-2026-11-13.json) · [Schema v0.4](../schemas/pc1x-layer-field-atlas-v0.4.json).

## Nuovo handoff PC1X Next: mappatura C2–C5 e bit Stereo 0x20

**Fonte:** resoconto del collaboratore del 13/11/2026, con dettagli di prove isolate nell'editor PC2 e lettura offline di un backup PC1X OS 1.01. I dati grezzi dei test editor e i dump hardware restano nel progetto PC1X Next. [Rapporto completo](pc1x-filter-stereo-handoff-2026-11-13.md).

### Filter Coarse nel PC2

| Nota nell'editor | Byte (corpo PC2 estratto, offset 378) | signed8 |
|---|---|---:|
| C2 | E8 | −24 |
| C3 | F4 | −12 |
| C4 | 00 | 0 |
| C5 | 0C | +12 |
| C#3 (precedente osservazione) | F5 | −11 |

Le quattro note C seguono la formula numerica **12 × (ottava − 4)**, coerente con un intervallo in semitoni rispetto a C4. C#3 dà −11, coerente con il singolo passo. Ogni prova di ottava cambia **soltanto il byte 378** nel corpo estratto PC2 da 1.096 byte; nel descrittore di 16 byte cambia solo la **terza posizione**. Il candidato PC1X corrispondente è **474**.

Questa è una prova **EDITOR_PC2** della rappresentazione per i valori testati, non una verifica della frequenza in Hz, dei limiti del parametro né della scala reale di Filter Coarse sulla PC1X. Il test **DEVICE_PC1X** già concluso ha modificato F4→00 e recuperato il dump identico, ma non ha misurato il DSP.

### Stereo: selettori A/B e nuovo bit di modalità

Nel Program **Stereo Grand** PC2 originariamente stereo, il selettore A punta alla keymap *Piano mp Left* (ID 5) e il B a *Piano mp Right* (ID 6). Le modifiche isolate A: ID 5→6 e B: ID 6→7 cambiano rispettivamente un solo byte negli offset estratti PC2 **357** e **353**, corrispondenti ai candidati PC1X **453** e **449**. Il selettore B può scegliere un campione denominato Left: il **nome del campione non garantisce il canale fisico**.

Nel Program **Solar Lead** PC2, la modifica isolata **Stereo OFF→ON** cambia solamente il bit **0x20**:
- layer 1: 02→22, offset PC2 estratto 201, candidato PC1X **297**;
- layer 3: 06→26, offset PC2 estratto 665, candidato PC1X **761**.

La posizione nel layer PC1X candidata è quindi **relativa 7** (assumendo prefisso 290 + stride 232). Mappa dei quattro layer:

| Layer | Byte modalità Stereo, bit 0x20 | Keymap B | Keymap A | Filter Coarse |
|---:|---:|---|---|---:|
| 1 | 297 | 448–449 | 452–453 | 474 |
| 2 | 529 | 680–681 | 684–685 | 706 |
| 3 | 761 | 912–913 | 916–917 | 938 |
| 4 | 993 | 1144–1145 | 1148–1149 | 1170 |

**DEVICE_PC1X:** il backup originale OS 1.01 è stato letto offline: **448–449 = 00 00**, candidato Keymap B ID 0. Non è stato modificato il campo B né il bit di modalità sulla PC1X. Nessun nuovo test hardware è stato eseguito.

### Nuova verifica indipendente del bit nel corpus ufficiale PC2

La scansione STAT_PC2 ha misurato 293 layer da 128 Program GM ufficiali:

| Bit 0x20 | Layer | Keymap B=0 | Keymap B=999 | Keymap B diversa |
|---|---:|---:|---:|---:|
| **ON** | **17** | **0** | **0** | **17** |
| **OFF** | **276** | **56** | **186** | **34** |

La distribuzione rende il bit 0x20 un **candidato forte di modalità stereo/dual-keymap nel formato PC2**, indipendentemente dagli esperimenti dell'editor. Tuttavia, 34 layer mantengono una B diversa da 0/999 anche con il bit spento: **la semplice presenza della seconda keymap non attiva la modalità**. In *Grand Piano* e *Bright Grand*, il byte relativo 7 vale **26** nei primi tre layer e le coppie A/B sono 5/6, 3/4 e 1/2.

**Non ancora provati:** lo stato/uso di questo bit su PC1X OS 1.01; Left/Right fisici; equivalenza OS 2.02; variazioni acustiche misurate.

Sono dati a livelli distinti STAT_PC2, EDITOR_PC2 e DEVICE_PC1X. Nessuno autorizza l'installazione di Program arbitrari.

## Tre livelli di evidenza (da non confondere)

| Livello | Sigla dati | Che cosa dimostra | Che cosa non dimostra |
|---|---|---|---|
| **1. Correlazione statistica** | `STAT_PC2` | Posizioni e distribuzioni in 293 layer da 128 Program PC2 ufficiali | Identità musicale e funzionamento PC1X |
| **2. Modifica controllata editor PC2** | `EDITOR_PC2` | Un singolo controllo dell'editor PC2 produce una differenza localizzata nel Program | Compatibilità o effetto sul motore PC1X |
| **3. Roundtrip reale PC1X** | `DEVICE_PC1X` | Il PC1X con OS riportato 1.01 accetta/conserva/restituisce precisi byte cambiati, con rollback; validatore eseguito sui dump dal collaboratore | Effetto acustico certo, compatibilità OS 2.02 o accettazione di valori arbitrari |

**Le prove su PC1X 1.01 confermano soltanto l'eco dei byte 453 e 474**, non del secondo selettore keymap. I raw SysEx PC1X e gli export isolati PC2 non sono pubblicati. [Metadati delle nuove prove](../evidence/pc1x-next-cross-editor-2026-11-13.json).

## Risultato nuovo: identificativo keymap a 16 bit, big-endian (PC2)

Il corpus di 128 Program GM PC2 contiene 293 layer candidati, distribuiti come corpo comune di 290 byte + layer da 232 byte. Nei layer, i byte relativi **162 e 163**, interpretati come intero a **16 bit big-endian** (`id = 256*byte162 + byte163`), riproducono keymap ufficialmente documentate da Kurzweil.

| Program PC2 | Byte alto | Byte basso | ID | Nome keymap nel manuale PC2 |
|---|---:|---:|---:|---|
| Synth Bass 1 | 0 | 174 | 174 | Sawtooth Wave |
| Marimba | 1 | 18 | 274 | Marimba |
| Vibraphone | 1 | 24 | 280 | Layer Vibes |
| Seashore | 3 | 231 | **999** | Silence |

Il caso **999 Silence** è discriminante: non potrebbe essere rappresentato dal solo byte 163. Questo dimostra che la coppia **162–163** è una rappresentazione credibile di un ID completo PC2 (valore 16 bit). Sul corpus, la distribuzione del byte alto è:
- 0 per **186 layer**;
- 1 per **106 layer**;
- 3 per **1 layer** (Seashore, ID 999).

Gli ID ricostruiti sono **119 distinti**, da 1 a 999. La disposizione e i nomi di keymap 174, 177, 274, 280 e 999 coincidono con l'appendice *PC2 Keymaps* del [PC2 Musician's Guide ufficiale](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf).

### Controllo sugli offset vicini

Su 293 layer:
- relativo **162**: soltanto valori 0, 1 o 3 (un probabile byte alto);
- relativo **163**: 103 valori diversi, fra cui molti ID documentati;
- relativo **164**: valore **0 in tutti e 293**.

Nel sottoinsieme documentato di 19 keymap, **94/293** valori del byte 163 corrispondono a ID noti; nei byte vicini 162 e 164 le corrispondenze sono zero. È una verifica di coerenza **su un sottoinsieme**, non una verifica esaustiva dell'intera tabella.

## Mappa candidata per PC1X Next — quattro layer

Il dump riferito per Solar Lead (OS indicato 1.01) ha 1.218 byte decodificati, perciò la seguente struttura è **compatibile**:

`base_layer(i) = 290 + 232*i`, con `i = 0,1,2,3`.

| Layer | Keymap B (selettore PC2) | Keymap A (campo già testato su PC1X) | Filter Coarse candidato |
|---:|---:|---:|---:|
| 1 | **448–449** | **452–453** | **474** |
| 2 | 680–681 | 684–685 | 706 |
| 3 | 912–913 | 916–917 | 938 |
| 4 | 1144–1145 | 1148–1149 | 1170 |

**Nota cruciale:** PC1X Next ha modificato **solo il byte basso 453**, 174→177; il validatore eseguito dal collaboratore sui file locali ha confermato l'isolamento della modifica. Il campo **448–449** è stato individuato con un secondo controllo isolato dell'**editor PC2**, non è stato ancora testato sulla PC1X. Le etichette A/B sono **neutre per il PC1X**: in Stereo Grand PC2 originale A seleziona un campione denominato Left e B un campione denominato Right, ma non abbiamo provato le uscite fisiche. Il nuovo candidato per il controllo Stereo è il bit **0x20** al relativo 7; resta **non testato sulla PC1X**.

### Seconda coppia keymap: confronto indipendente su 293 layer PC2

L'analizzatore [profile_pc2_stereo_keymap_pairs.py](../tools/profile_pc2_stereo_keymap_pairs.py) interpreta il relativo **158–159** come un possibile ID a 16 bit, separato da quello relativo **162–163**. I risultati sul banco GM ufficiale sono:

| Misura | Keymap A (162–163) | Keymap B (158–159) |
|---|---:|---:|
| ID distinti | **119** | **20** |
| ID 0 | 0 layer | **56 layer** |
| ID 999 (*Silence*) | raro | **186 layer** |

Le due coppie sono **differenti in 284 layer su 293**; coincidono soltanto in 9. Nel Program PC2 *Grand Piano* compaiono coppie A/B **5/6, 3/4 e 1/2** nei primi tre layer: una disposizione coerente con campioni associati ma distinti, come potrebbe avvenire in una rappresentazione stereo.

**Non confondere questa correlazione con l'attivazione stereo:** il valore 999 potrebbe fungere da risorsa silenziosa o da segnaposto, ma l'assenza di utilizzo e il significato di 0 non sono dimostrati. In Stereo Grand PC2 originale A contiene un campione chiamato Left e B Right, ma non abbiamo verificato le uscite fisiche né il PC1X. Un controllo editor PC2 successivo identifica un **candidato bit Stereo 0x20** al relativo 7, ancora non testato su PC1X.

L'editor PC2 isolato è una seconda prova, indipendente dal corpus: i due selettori keymap producono modifiche in **due campi distinti**, corrispondenti al **448–449** e al **452–453** del primo layer. Sul PC1X Next, soltanto **453** è stato modificato e restituito con esito positivo.

[Workflow dell'analisi PC2](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43412201023), rapporto `pc2-stereo-selector-pairs.json`.

### Identificativi keymap 174 e 177

- 174 = **Sawtooth Wave**, dente di sega.
- 175 = Saw Wave Dull.
- 176 = Saw Wave Duller.
- 177 = **Saw Wave Dullest**, dente di sega più smorzato.

La sostituzione 174→177 nel **solo primo layer** è quindi una modifica musicalmente significativa **se** il motore utilizza il campo come quello del PC2; una differenza uditiva sottile sarebbe plausibile perché le altre tre sorgenti restano invariate. Non abbiamo una misura dello spettro né una prova che il PC1X abbia effettivamente suonato la nuova keymap.

L'esempio didattico *PC2 Made Easy* (sezione Timbre, esempi sulle keymap) descrive proprio l'uso di Sawtooth Wave e Saw Wave Dullest in diversi layer, e l'appendice PC2 associa le rispettive numerazioni.

## Byte relativo 184 — Filter Coarse nell'editor PC2, scala PC1X sconosciuta

L'altro test PC1X Next modifica il byte assoluto **474 = 290+184**, da **F4 (244)** a **00 (0)**, con ritorno byte-identico. I valori compaiono anche nel corpus PC2, dove questo byte assume **88 valori distinti**.

La lettura di F4 come un intero **signed 8-bit** produrrebbe **-12**, e 00 produrrebbe **0**, ma questa è **solo una possibile rappresentazione numerica**: non è dimostrato che siano semitoni, centesimi, Hz, cutoff o Filter Coarse. I Program PC2 che condividono F4 includono 5th Saw Wave, Grand Piano e Alto Sax; la variabilità è reale ma il significato non è inferibile dal solo confronto dei nomi.

**Nuova prova controllata PC2:** nell'editor PC2 isolato, cambiando **Filter Coarse di Solar Lead da C3 a C4**, varia **un solo byte** nel Program decodificato, proprio il candidato assoluto **474**. Il **descrittore originale di 16 byte** corrisponde a quello nel dump PC1X secondo il confronto del collaboratore, ma i byte del descrittore non sono stati forniti qui. Questo è un sostegno funzionale forte per l'etichetta *Filter Coarse nel formato PC2*. **C3/C4 sono valori visualizzati nell'editor; il nuovo handoff li associa a F4/00, ma la conversione fisica sulla PC1X non è dimostrata**. Non sappiamo ancora come tradurre i valori nel PC1X in Hz, semitoni o altre unità.

**Roundtrip PC1X OS 1.01:** sullo stesso offset 474, il PC1X ha restituito **F4 → 00** identico al file trasmesso e il rollback al backup originale; l'agente hardware ha eseguito il nostro validatore sui file reali con esito positivo. La differenza sonora rimane una percezione qualitativa non misurata. Questo prova conservazione e recupero del byte, **non** che la scala del filtro sia identica fra PC1X e PC2.

## Analisi statistica del contesto DSP (nuovo risultato offline)

Su **293 layer candidati** dei Program ufficiali PC2 sono stati misurati i byte relativi **178–190** per comprendere la struttura attorno al candidato filtro 184.

| Posizione relativa | Valori distinti | Osservazione |
|---:|---:|---|
| 180 | 3 | valori 1/2/3 |
| 182 | **1** | **50 esadecimale in tutti i 293 layer** |
| 183 | **19** | 2 (103 layer), 15 (42), 16 (26), 19 (25), altri |
| 184 | **88** | da 0 a 255, con valori alti e bassi |
| 185 | 5 | **0 in 286 layer su 293** |

Nei **103 layer** con valore 183 = 2, il valore 184 assume **53 valori distinti**. Nei 12 layer con 183 = 61, il valore 184 è sempre 0. Queste distribuzioni sono **compatibili** con una zona a struttura tipizzata (ad esempio selettore e parametro), ma non ne determinano il significato.

Esempio estratto dalla decodifica **PC2** del Program *5th Saw Wave*, layer 1:

- relativi 180–185: `01 00 50 02 F4 00`.
- il relativo 184 contiene **F4**, lo stesso valore iniziale riferito dal PC1X Next per il byte assoluto 474.

**Non identificato:** se il byte 183 sia un ID DSP, se 184 sia davvero Filter Coarse, se 0x50 sia un tag oppure una costante, e quali unità siano utilizzate. La sola ripetizione di `50 02 F4` non dimostra che il PC1X esegua quell'operazione.

[Script di analisi indipendente](../tools/profile_pc2_dsp_neighbors.py) e [workflow completato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43410448385). I report JSON contengono soltanto statistiche e piccoli frammenti, non gli oggetti sonori completi.

## Stato di ciascun campo

| Campo | Statistica PC2 | Controllo editor PC2 | Roundtrip su PC1X 1.01 |
|---|---|---|---|
| Keymap A, relativi 162–163 (452–453 layer 1) | ID a 16 bit compatibili con tabella ufficiale, incluso 999 | Cambia con un selettore keymap | **Sì, sul byte basso 453** (174→177), validatore locale passato |
| Keymap B, relativi 158–159 (448–449 layer 1) | **20 ID su 293 layer**, spesso 999 Silence (186) o 0 (56) | Cambia con un altro selettore keymap | **No**, ancora solo candidato per PC1X |
| Filter Coarse, relativo 184 (474 layer 1) | 88 valori; regione DSP strutturata | **Sì:** C3→C4 modifica soltanto 474, descrittore 16 byte originale uguale a PC1X | **Sì**, F4→00 memorizzato/restituito; significato audio e unità ignoti |

**Compatibilità OS 2.02:** nessuna delle prove hardware citate è stata effettuata su quella versione. Gli altri parametri di inviluppo, LFO, oscillatori e modulatori non sono ancora identificati.

## Codice per la ricerca e la consegna

- [profile_pc2_keymap_field.py](../tools/profile_pc2_keymap_field.py): profila il valore relativo 163 e confronta offset vicini.
- [verify_pc2_16bit_keymaps.py](../tools/verify_pc2_16bit_keymaps.py): ricostruisce ID a 16 bit, cerca 999 e raccoglie esempi su Program PC2.
- [inspect_pc1x_program_layers.py](../tools/inspect_pc1x_program_layers.py): legge **solo offline** un Program OS 1.01 da file .syx, visualizza keymap candidate e byte filtro, non modifica il file.
- [validate_pc1x_next_os101.py](../tools/validate_pc1x_next_os101.py): verifica localmente SHA-256, dimensioni, checksum e modifiche isolate.
- [Atlante JSON v0.3, con bit stereo e scala PC2 campionata](../schemas/pc1x-layer-field-atlas-v0.3.json).
- [Evidenze esterne PC1X Next](pc1x-next-os101-direct-observations.md).
- [Modifiche controllate editor PC2 e validazione locale](../evidence/pc1x-next-cross-editor-2026-11-13.json).
- [Profilazione dei due selettori nel corpus PC2](../tools/profile_pc2_stereo_keymap_pairs.py).

Comando *solo quando il file locale è accessibile*, senza uso della tastiera:

```bash
python tools/inspect_pc1x_program_layers.py /path/to/pc1x-backup.syx --decoded-size 1218 --output reports/layer-atlas.json
```

L'agente di ricerca non richiede nuovi test MIDI e non marca questi campi come installabili senza verifica del modello/versione e delle dipendenze Sound ROM. I raw .syx e i firmware proprietari **non** vengono pubblicati.
