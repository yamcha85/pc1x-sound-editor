# DSP1 in PC2 Manager: selezione binaria verificata da A/B, rollback incompleto

> **Aggiornamento del 14/11/2026:** il successivo esperimento ha **isolato Clipping** sotto DSP1=2POLE LOWPASS: relativo **227 `05`=Medium, `06`=None**, con ritorno E byte-identico ad A1, e ha mappato una terza funzione DSP1 **NOTCH FILTER `04`**. L'ambiguità del precedente C con byte `01` **resta irrisolta**. Si veda il [rapporto aggiornato DSP1/Clipping](pc2-manager-dsp1-clipping-notch-2026-11-14.md); le descrizioni sotto riportano lo stato delle prove precedenti.


**13 novembre 2026** · **Atlante v0.10** · Fonte: README (8).md di PC1X Next. Ambientazione: **PC2 Manager 1.1**, Wine isolato, rete disattivata, MIDI simulato, **copia Internal.pc2** e Program *Solar Lead*, layer1 Single Layer Edit. Nessuna prova sulla PC1X, nessuna scrittura firmware.

## Risultato conclusivo della selezione DSP1 nell'editor

Il riferimento normalizzato **A0 e A1 è identico byte per byte su tutto il file**, mentre la selezione della funzione **BANDPASS FILT** al posto di **2POLE LOWPASS** è persistita dopo chiusura e riapertura di **B**. Il confronto completo **A1→B** di due file di **82.752 byte** presenta **una sola differenza**.

| Controllo PC2 Manager | Prima / A1 | Dopo / B | Corpo PC2 | Relativo layer | Offset nel file | Candidato PC1X OS 1.01 layer1 |
|---|---|---|---:|---:|---:|---:|
| DSP1 Function | 2POLE LOWPASS `02` | BANDPASS FILT `03` | **377** | **183** | **50751** | **473** |

Questa è una **mappatura EDITOR_PC2 a due valori** fortemente sostenuta dal rapporto binario e dalla riapertura del file, non una tabella universale dei DSP. I restanti valori del campo relativo 183, di cui **19 distinti** erano già stati individuati nel banco ufficiale PC2 GM, non ricevono nomi per inferenza. Neppure il byte relativo **199** è stato ancora collegato a una funzione DSP tramite una modifica editor verificata.

**Importante per gli offset:** nel file normalizzato il corpo Solar Lead da **1096 byte** inizia a offset **50374**; il suo primo layer inizia a offset **194**. L'aritmetica è quindi: `50374 + 194 + 183 = 50751`. L'offset candidato PC1X OS dichiarato 1.01 del primo layer è `290 + 183 = 473`, derivato dal solo allineamento già documentato del Program Solar Lead. Gli offset strutturali candidati nei quattro layer PC1X sono **473, 705, 937, 1169**; nessuno è stato modificato via DEVICE_PC1X.

## Cronologia A0/A1/B/C e integrità dichiarata

| File | Riappare dopo riapertura | Byte | SHA-256 file riportato |
|---|---|---:|---|
| A0.pc2 | 2POLE LOWPASS, Clipping Medium | 82752 | `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d` |
| A1.pc2 | 2POLE LOWPASS, Clipping Medium | 82752 | `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d` |
| B.pc2 | BANDPASS FILT | 82752 | `302338af799d22d2b14bfa8055d39e5bcf932b97a9345a026bac89231fcadc4a` |
| C.pc2 | 2POLE LOWPASS, Clipping Medium | 82752 | `ad0d036d43764eb93136832f3080a17c894e0985390b18f4b74cd178a0ba015f` |

Il file originale da cui è iniziata la prova era un **contenitore da 160492 byte**, SHA-256 `a178451ae1684430e7f4baf8a574e9e3748487a9e38af23ce62287acd6ca439c`. Il **primo salvataggio GUI** ha riscritto il contenitore come file da **82752 byte**; **non** associare i cambiamenti dell'intero contenitore iniziale a una modifica DSP. Il primo Save As in GUI ha anche composto un nome iniziale non desiderato, `abc-source.pc2abc-A0.pc2`, poi il collaboratore ne ha copiato invariati i byte in `A0.pc2`. Il riferimento **A1 normalizzato**, dopo riapertura e salvataggio senza modifiche, è invece pienamente confrontabile con B e C.

Il collaboratore riferisce per il corpo Program A1 hash `4a72cf7805b310af8e596bc4a1d2b73eb54b0a96d83f155f39c6d17f2e701efa`; **è diverso** dal precedente riferimento `manual-off.body` `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b` usato in altri esperimenti. Non equiparare i due body senza confronto esplicito, né trasferire baseline e stati Natural OFF automaticamente.

## Esito del ripristino: etichetta originale, ma differenza residua

| Confronto | Differenze byte sull'intero file | Relative layer | Descrizione |
|---|---:|---|---|
| A0→A1 | **0** | — | Salvataggio stabile |
| A1→B | **1** | 183: `02→03` | DSP1 cambiato e persistito |
| B→C | **2** | 183: `03→02`; 227: `05→01` | Selettore torna, ma un campo residuo cambia |
| A1→C | **1** | 227: `05→01` | **Rollback binario non identico** |

Il byte **relativo 227** si trova nel corpo PC2 all'offset **421**, nel file normalizzato all'offset **50795** (`50374 + 194 + 227`). Se la struttura del Program PC1X OS dichiarato 1.01 corrispondesse per Solar Lead, gli offset candidati sarebbero **517, 749, 981, 1213**; l'ultimo, con relativo 227, è **fuori dai 206 byte del quarto layer direttamente confrontati**, quindi soltanto una proiezione.

Dopo il ritorno dell'algoritmo nell'editor, **Clipping** era inizialmente **None** e il collaboratore lo ha ripristinato manualmente a **Medium**; C si è riaperto con queste etichette visibili. **Non è dimostrato** che il byte 227 rappresenti Clipping, né che il cambiamento dipenda esclusivamente dalla funzione DSP: non ci sono varianti isolate di quel controllo. Per questa ragione **non è stato aggiunto un campo semantico per 227 all'atlante**.

## Qual è il livello della prova?

- **EDITOR_PC2:** il rapporto riferisce un esperimento A/B con salvataggio stabile, riapertura e una sola differenza a relativo 183. Le etichette campionate sono quindi `02 = 2POLE LOWPASS`, `03 = BANDPASS FILT` **per il contesto studiato**.
- **STAT_PC2:** i 293 layer del banco ufficiale PC2 GM mostrano 19 codici al relativo 183, ma le etichette DSP di quei Program non sono ancora state acquisite in PC2 Manager.
- **DEVICE_PC1X:** nessuna scrittura/rilettura, nessuna misura audio per DSP1. Compatibilità dei User Program del firmware OS **2.02** sconosciuta.

Il file che abbiamo ricevuto è il **README**, non i file binari `A0.pc2/A1.pc2/B.pc2/C.pc2`, `manifest.json` o gli screenshot. Pertanto lo script [`inspect_dsp1_function.py`](../tools/inspect_dsp1_function.py) e i test possono validare **solo l'aritmetica, la coerenza dei metadati e la sicurezza del decoder**, non ricalcolare in questo repository gli SHA-256/diff dei file locali. Il decoder restituisce un'etichetta solo per i **due codici osservati** e mostra il byte 227 come **unassigned**.

## Prossimi esperimenti prioritari per PC1X Next

1. **Clipping isolato, una sola variabile.** Da A1 normalizzato e riaperto con 2POLE LOWPASS, cambia **solo Clipping Medium→None**, salva come D, chiudi e riapri; produci diff completi A1→D, quindi ripristina Medium e controlla il ritorno byte-identico a A1. Se 227 cambia, registra la correlazione; non attribuirgli il significato finché i test non sono ripetuti.
2. **Dipendenze automatiche del DSP.** Sempre da A1, confronta le etichette e i valori visibili di tutti i controlli *prima e subito dopo* la selezione di BANDPASS, prima di ulteriori modifiche e dopo la riapertura; valuta se la transizione può cambiare parametri che l'interfaccia non evidenzia.
3. **Terzo DSP controllato, se stabile.** Da A1, seleziona una terza funzione effettivamente presente nel menu, salva e riapri E; determina se il relativo 183 cambia da 02 a un codice diverso e se altri byte cambiano. Non inventare valore atteso o formula.
4. **Sospendere importazione GMRAM** fino a quando si comprende la normalizzazione/Save As ed esiste un percorso verificato di ingresso MIDI o import nativo; non convertire a mano `.mid`→`.pc2` e non modificare byte sconosciuti o il PC1X fisico.

[Metadati A/B/C](../evidence/pc2-manager-dsp1-ab-c-2026-11-13.json) · [Atlante v0.10](../schemas/pc1x-layer-field-atlas-v0.10.json) · [Studio precedente dei record DSP](pc2-dsp-structural-records-2026-11-13.md).
