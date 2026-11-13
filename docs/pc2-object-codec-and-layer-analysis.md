# Reverse engineering offline: struttura dei Program PC2 e implicazioni per PC1X

**Aggiornamento 13/11/2026:** PC1X Next ha riferito un Program PC1X reale (OS dichiarato 1.01) con 1.218 byte decodificati e modifiche ai byte **453** e **474**, allineate con i campi relativi PC2 **163** e **184**. Sono disponibili soltanto hash e metadati; il corpus raw non è stato verificato qui e l'OS 2.02 non è stato testato. Vedi [osservazioni PC1X Next](pc1x-next-os101-direct-observations.md).

**13 novembre 2026 — ricerca senza tastiera, sola lettura.**

## Risultato principale: decoder validato su 138 Program ufficiali PC2

Abbiamo analizzato 128 Program da [GMRAM.zip](https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip) e 10 Program da [PC2Ep.zip](https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip). Tutti i messaggi sono stati letti con [decode_pc2_program_objects.py](../tools/decode_pc2_program_objects.py) e verificati in [GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43390264397).

### Framing SysEx osservato

I 138 messaggi seguono una struttura che il parser può attraversare senza ipotizzare offset di inizio dati fissi:

| Parte | Collocazione | Significato/Stato |
|---|---|---|
| F0 | byte 0 | inizio SysEx, confermato |
| 07 | byte 1 | manufacturer ID Kurzweil, confermato |
| 00 78 09 01 0A | byte 2–6 | costanti osservate nei file PC2, semantica esatta non verificata |
| 01 xx | byte 7–8 | campo identificativo, valore decodificato come base 128; significato da confermare |
| 00 | byte 9 | costante osservata |
| hi lo | byte 10–11 | lunghezza **binaria decodificata**, base 128: \`hi*128+lo\` |
| 00 | byte 12 | costante osservata |
| ASCII + 00 | dal byte 13 | nome del Program con terminatore zero |
| form | subito dopo il terminatore del nome | 1 = bitstream 7 bit, 0 = nibble 4 bit |
| dati codificati | dopo form | lunghezza deterministica da form e campo hi/lo |
| byte finale + F7 | dopo i dati | 1 byte di controllo **non ancora identificato** + terminatore SysEx |

### Le due codifiche sono state verificate

- **GMRAM (128 messaggi):** form = 1, lunghezza codificata \`ceil(N*8/7)\`, bitstream MSB-first. Per ogni Program il decoder ottiene esattamente N byte. Ricodifica identica tranne gli eventuali bit di padding finali.
- **PC2Ep (10 messaggi):** form = 0, lunghezza codificata \`2*N\`, coppie di nibble 0..15 per ogni byte binario. Ogni Program decodificato è lungo **1.306 byte**, come indicato dal campo di dimensione.
- Per **138/138 messaggi** il payload termina esattamente **due byte** prima della fine del messaggio (un byte di controllo e F7). Non sono state trovate eccezioni in questi archivi.

Il formato ricorda la documentazione tecnica del Kurzweil KSP8 (due forme di packing), ma qui la corrispondenza è stata **verificata direttamente** sugli archivi PC2. Non prova ancora che il PC1X usi identico formato per i User Program.

### Layer: dimensioni e distribuzione

Nel banco GM PC2 i 128 oggetti si dividono in quattro misure:

| Byte decodificati | Numero Program | Modello di layer ipotizzato |
|---:|---:|---:|
| 522 | 41 | 290 + 1×232 |
| 754 | 31 | 290 + 2×232 |
| 986 | 34 | 290 + 3×232 |
| 1.218 | 22 | 290 + 4×232 |

Il modello spiega perfettamente **tutte le dimensioni**, ma non basta a dimostrare la funzione di ogni campo. Nella segmentazione candidata con prefisso comune di 290 byte e record di layer da 232:
- **223/290** posizioni del prefisso sono identiche in tutti e 128 i Program GM, mentre le altre variano;
- **70/232** posizioni relative sono costanti confrontando tutti i **293 record di layer ipotizzati**;
- la posizione relativa **163** varia in 103 valori distinti; la posizione relativa **184** in 88 valori. Non abbiamo ancora identificato quale parametro rappresentino.

Il programma di analisi della variabilità è [profile_pc2_parameter_candidates.py](../tools/profile_pc2_parameter_candidates.py), verificato nel [workflow](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43390871591).

### Program molto simili: buoni candidati per decodificare i parametri

In un confronto byte per byte tra i Program della stessa dimensione:

| Coppia PC2 | Byte diversi su 522 | Differenze nella sezione candidata dei layer |
|---|---:|---:|
| Gtr Fret Noise / Gun Shot | 16 | 16 |
| Finger Bass / Slap Bass 2 | 17 | 17 |
| Oboe / Bassoon | 20 | 20 |
| Oboe / Clarinet | 23 | 23 |
| Overdrive Gtr / Distorted Gtr | 31 | 31 |

In queste coppie il prefisso di 290 byte è invariato (salvo altre coppie non elencate). Questo è un ulteriore indizio a sostegno del modello **prefisso comune + layer parametrizzati**, senza ancora rivelare la semantica musicale dei byte.

Le posizioni assolute **453, 506, 508, 509, 517** ricorrono spesso tra le differenze delle coppie più simili; il byte 453 corrisponde alla posizione 163 nel primo record ipotizzato. Questi offset sono **candidati per ulteriori ricerche**, non identificazioni di un filtro, oscillatore o keymap.

**Non dedurre la funzione di un campo soltanto confrontando due nomi di strumenti diversi.** Oggetti differenti possono condividere molte parti della definizione per ragioni tecniche non ovvie.

### Byte finale di controllo — aggiornamento verificato

Il checksum ora è **stato identificato e verificato su 138/138 Program PC2**. La regola pubblicata nella documentazione Kurzweil K2600/KSP8 è `xsum = sum(encoded MIDI data) & 0x7F` (il campo dati MIDI codificati **senza header**). Si applica nei nostri esempi sia a `form=1` sia a `form=0`.

Il test `decode → re-encode` ricostruisce **138/138 messaggi identici byte per byte**, conservando l'header originale. È prova della rappresentazione del *payload* e del checksum per Program PC2 invariati, non prova di modifiche arbitrarie né compatibilità PC1X.

Vedi [rapporto verificato](sysex-checksum-and-flash-milestone-2026-11-13.md), [script checksum](../tools/verify_pc2_program_checksum.py) e [script roundtrip](../tools/verify_pc2_program_roundtrip.py).

## Confronto diretto col firmware PC1X

È stato eseguito un confronto tra i Program PC2 e sei differenti decodifiche candidate dei **31 blocchi distinti** del firmware PC1X OS 2.02, per un totale di **2.031.616 byte per rappresentazione**.

- Campione: **28 frammenti di 24 byte** di complessità sufficiente, derivati da 32 Program GM e 5 Electric Piano PC2.
- **0 corrispondenze identiche** nelle sei rappresentazioni ([report](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43390557832)).
- È un risultato **limitato dal campionamento e dai formati**. Non dimostra che il PC1X non contenga i preset: il README ufficiale PC1X v2.02 conferma esplicitamente che l'update contiene OS e Preset Objects combinati.
- Mancano ancora delimitazione precisa della sezione Preset Objects nel firmware PC1X, checksum/framing del Boot Block e decodifica degli oggetti PC1X.

## Ricerca su PC2 Manager

Un forum del 2006 descrive **PC2 Manager 1.1** come editor software che accede a keymap, filtri, LFO, ASR/FUN e impostazioni non presenti nei menu. Un forum del 2018 segnala la possibilità di modificare Program e trasferire l'intero oggetto via SysEx.

- [Discussione storica 2006](https://www.musiker-board.de/threads/der-grosse-kurzweil-thread.157418/)
- [Discussione sul comportamento dell'editor](https://ksetlist.com/community/kurzweil-discussion/pc2r-sysex/)
- [Annuncio disponibilità PC2 Manager 1.1, 2013](https://www.kvraudio.com/forum/viewtopic.php?t=383023)

**Stato:** fonti secondarie, codice sorgente e compatibilità effettiva PC1X non verificati. Non eseguire binari di provenienza non verificata né assumere che il programma supporti il PC1X senza prove.

## Prossimi obiettivi offline, in ordine

1. **Delimitare OS rispetto ai Preset Objects del PC1X**: trovare struttura di container e blocchi, senza confondere la trasmissione SysEx del Boot Block con l'oggetto Program.
2. Trovare e verificare un identificativo/record PC1X in grado di collegarsi al modello PC2 **290 + 232×N** oppure documentare differenze strutturali.
3. Individuare campi PC2 significativi con confronto di Program e materiale tecnico, senza assegnazioni arbitrarie.
4. Ricostruire il controllo di integrità SysEx e un roundtrip invariato su oggetti reali di esempio (offline).
5. Solo dopo, produrre uno **schema di sound recipe validato** per l'altro agente, separando un parametro interno dall'effettiva possibilità di scriverlo nel PC1X.

## Sicurezza e handoff

La ricerca qui è esclusivamente **read-only**. L'altro agente che ha accesso alla tastiera è responsabile di backup, test di import in slot di prova, verifica sul dispositivo reale e ripristino.

Nessun dump proprietario, firmware o pacchetto MIDI di installazione è incluso nel repository. Tutte le misure discendono dalle fonti ufficiali scaricate temporaneamente su GitHub Actions e dagli script disponibili nel progetto.
