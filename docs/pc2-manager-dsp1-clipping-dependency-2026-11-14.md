# PC2 DSP1 / Clipping: doppia coppia LOWPASS, bit 0x04 ancora ignoto

**14 novembre 2026 · Atlante v0.12 · Fonte: README (10).md e manifest.json ricevuti da PC1X Next**

## Ambito
PC2 Manager 1.1 in Wine isolato (rete assente, MIDI simulato); Solar Lead, layer 1, Natural ON. Tutti gli esperimenti descritti sono **EDITOR_PC2**, non test di scrittura, eco o audio sulla PC1X. I file di ricerca sono 82.752 byte normalizzati, corpo Solar Lead inizia a 50.374, layer1 al relativo 194. Gli offset sono zero-based.

## Risultato osservato

| Riferimento LOWPASS (DSP1 rel183 = 02) | Display Clipping | Raw rel227 | Offset file |
| --- | --- | --- | --- |
| A1, E | Medium | `05` | 50795 |
| D | None | `06` | 50795 |
| C0, C2 | Medium | `01` | 50795 |
| C1 | None | `02` | 50795 |

Due cicli Clipping isolati, entrambi con rollback **dichiarato** byte-identico sull'intero file:
- A1 `05` → D `06` → E `05` (E=A1).
- C0 `01` → C1 `02` → C2 `01` (C2=C0).

A parità di algoritmo DSP1 LOWPASS e display Clipping, C0 differisce da A1 solo al relativo 227 (`05→01`), mentre C1 differisce da D solo nello stesso byte (`06→02`). Le due coppie differiscono **esattamente per bit `0x04`**. Il bit resta invariato negli edit Clipping, ma il suo significato non è noto: non considerarlo un flag già decodificato.

## BANDPASS e NOTCH: limite dell'interfaccia

- **B→B0**, DSP1 `03` BANDPASS, rel227 `05`: salvare e riaprire non cambia nessun byte. Nella pagina DSP1 mostrata **Clipping non è presente**.
- **F→F0**, DSP1 `04` NOTCH, rel227 `01`: salvataggio e riapertura invariati. Anche qui **Clipping non è presente**.
- **C→C0**, DSP1 `02` LOWPASS rel227 `01`: salvataggio invariato, l'editor mostra Clipping Medium.

Non possiamo sostenere un valore Clipping visibile per BANDPASS o NOTCH, né assenza di una funzione nel motore sonoro.

## Metadati e limiti della verifica

Gli upload contengono soltanto **README (10).md** e **manifest.json** con dieci file dichiarati (A1/B/C/D/F/F0/B0/C0/C1/C2), hash SHA-256, percorsi locali e otto coppie di diff. Le sorgenti binarie `.pc2` e le immagini non sono state consegnate: i relativi hash e i diff **non possono essere ricalcolati indipendentemente**. Il validatore verifica solo le attestazioni fornite, la struttura, la coerenza degli offset, gli stati e i ritorni.

Per il primo layer del corpo PC1X OS dichiarato 1.01 gli offset **473** (DSP1) e **517** (rel227) sono **candidati strutturali**; non esistono nuovi test hardware di questi due campi, né prove di compatibilità OS 2.02.

## Prossima priorità

1. Partire da **A1** e da **C0** con LOWPASS e Clipping Medium, non modificare Clipping, cercare un altro controllo GUI che differisca tra i due stati e che possa essere modificato isolatamente in modo da cambiare **solo bit 0x04** di rel227; non forzare byte grezzi e non attribuire nomi senza prove.
2. Documentare screenshot prima/dopo, salvataggio e riapertura, differenze sull'intero file e rollback esatto; provare possibilmente entrambi i sensi.
3. Se nessun controllo visibile permette di discriminare `0x04`, **registrare il blocco** e non tentare deduzioni universali; passare alla realizzazione di un **viewer read-only** PC1X basato sui campi già provati.
4. Mantenere separati `EDITOR_PC2` / `STAT_PC2` / `DEVICE_PC1X`. Niente flash, audio claim o modifiche cieche.

[Manifest importato](../evidence/pc2-manager-dsp1-clipping-dependency-2026-11-14.json) · [Atlante v0.12](../schemas/pc1x-layer-field-atlas-v0.12.json) · [Controlli sui metadati](../tools/verify_pc2_clipping_dependency_v012.py).

## Rapporto originale dell'agente

# Solar Lead: Clipping e funzione DSP1

## Metodo

PC2 Manager 1.1, Wine in contenitore isolato con rete `none` e MIDI simulato. Solar Lead, layer 1, Single Layer Edit, Natural ON. Si è lavorato su copie dei file PC2 già verificati; nessuna comunicazione con la PC1X e nessuna modifica firmware. Tutti i file confrontati misurano 82752 byte. I confronti riguardano l'intero file; gli offset sono zero-based. Il corpo Solar Lead inizia all'offset file 50374 e il primo layer all'offset 194 del corpo.

## Disponibilità del controllo

| Riferimento | DSP1, byte relativo 183 | Byte relativo 227 | Dopo riapertura |
|---|---|---|---|
| [F0](F0.pc2) | `NOTCH FILTER`, `04` | `01` | [Schermata](F0-reopen.png): Clipping non compare nella pagina DSP1 |
| [B0](B0.pc2) | `BANDPASS FILT`, `03` | `05` | [Schermata](B0-reopen.png): Clipping non compare nella pagina DSP1 |
| [C0](C0.pc2) | `2POLE LOWPASS`, `02` | `01` | [Schermata](C0-reopen.png): Clipping `Medium` |

F0 e B0 sono salvataggi da GUI senza modifiche, chiusi e riaperti: sono rispettivamente identici sull'intero file a [F](../pc2-dsp-clipping-2026-11-14/F.pc2) e [B](../pc2-dsp-abc-2026-11-13/B.pc2). Nelle pagine DSP1 mostrate per NOTCH e BANDPASS non compare un controllo Clipping: non è stato possibile rilevare un valore visualizzato né eseguire la variazione e il ripristino richiesti per quelle funzioni. Questo non dimostra l'assenza di un possibile controllo altrove o il comportamento del motore sonoro.

## Ciclo sul precedente C

Il salvataggio da GUI senza modifiche C→C0 mantiene `01` ed è byte-identico a [C](../pc2-dsp-abc-2026-11-13/C.pc2); C0, riaperto, mostra `Medium`. Cambiando esclusivamente Clipping a `None`, il file [C1](C1.pc2), chiuso e riaperto, [mostra None](C1-reopen.png). Riportando il controllo a `Medium` si ottiene [C2](C2.pc2): dopo riapertura [mostra Medium](C2-reopen.png) ed è identico a C0 su tutti i byte.

| Confronto completo | Offset file | Offset corpo | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| F → F0 | — | — | — | nessuna differenza |
| B → B0 | — | — | — | nessuna differenza |
| C → C0 | — | — | — | nessuna differenza |
| C0 → C1 | 50795 | 421 | 227 | `01 → 02` |
| C1 → C2 | 50795 | 421 | 227 | `02 → 01` |
| C0 → C2 | — | — | — | nessuna differenza |
| A1 → C0 | 50795 | 421 | 227 | `05 → 01` |
| D → C1 | 50795 | 421 | 227 | `06 → 02` |

I precedenti esperimenti LOWPASS avevano osservato `Medium 05 → None 06`. In questo ciclo si osserva `Medium 01 → None 02`. Le coppie corrispondenti differiscono per il bit `04`, che rimane invariato durante entrambi i cambi isolati di Clipping. **Ipotesi**, non dimostrazione: il byte potrebbe contenere anche un'informazione indipendente dal valore Clipping. Il significato del bit e la codifica completa restano ignoti. La differenza fra C e A1 non autorizza a dedurre quale impostazione audio sia effettivamente diversa.

## Hash e artefatti

| File | SHA-256 |
|---|---|
| F e F0 | `e8f6a5f82e1f0a9640da342c815ca3f48cf3c4af28bc88ed2fa75b5fee913148` |
| B e B0 | `302338af799d22d2b14bfa8055d39e5bcf932b97a9345a026bac89231fcadc4a` |
| C, C0 e C2 | `ad0d036d43764eb93136832f3080a17c894e0985390b18f4b74cd178a0ba015f` |
| C1 | `dac28d81c1ef83dc28e71a3235735ac949c3e41c206eb1a7fe8c150c711a67dc` |
| A1 | `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d` |
| D | `526300cb492b4f9801ac63500bae6ffe3e9b4973f43986bceb0aaf248ca40e5f` |

Il [manifest](manifest.json) registra percorsi locali, hash, valori dei byte e differenze complete, oltre agli hash degli screenshot. Prima di ampliare a una quarta funzione DSP1 è più utile capire come varia il bit `04` nello stesso LOWPASS mediante una modifica isolata: le due funzioni esaminate qui non espongono Clipping nella pagina DSP1.
