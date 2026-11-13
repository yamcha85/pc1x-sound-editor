# PC2 GM: otto finestre DSP estratte, etichette editor ancora assenti

**13 novembre 2026** · Fonte: rapporto preliminare PC1X Next `README (6).md` condiviso dall'utente. È un dataset di **otto coppie Program/layer** tratte da un banco PC2 GM, con **34 byte da offset relativo 182 a 215** e SHA-256 del **frame SysEx completo** e del **corpo Program completo**. Questa fase **non contiene nuove schermate PC2 Manager**, né prove hardware PC1X, né risposta alla domanda sulla possibilità di sostituire DSP in PC2 Manager.

## Cosa è stato consegnato

Il collaboratore riferisce di aver usato `tmp/PC2-GMRAM-reference.zip` (SHA-256 `51420cac4105bcef3278242621c3ac28b209f9ffee190ec41faecf5c279b3f10`), file interno `GMRAM.mid`. Per la corrispondenza esatta è importante considerare **nome Program, numero layer, lunghezza dell'oggetto e hash dell'intero frame/corpo**, non soltanto i due byte estratti.

| Program PC2 GM | Layer | Relative 183 | Relative 199 |
|---|---:|---|---|
| Grand Piano | 2 | `05` | `3C` |
| Elec Piano 2 | 1 | `10` | `0F` |
| Elec Piano 2 | 2 | `02` | `0F` |
| Glockenspiel | 1 | `0F` | `22` |
| Gtr Harmonics | 1 | `02` | `3C` |
| Fretless Bass | 2 | `13` | `0F` |
| Flute | 2 | `3D` | `3C` |
| Bottle Blow | 2 | `03` | `3C` |

In ognuno degli otto campioni, all'interno della finestra:
- il relativo **182** vale `50` e il relativo **198** vale `51`;
- il relativo **214** vale `52`, seguito da **215=`01`**;
- i valori a **183** e **199** differiscono fra alcuni Program/layer.

I layer **1 e 2 di Elec Piano 2** condividono **correttamente** lo stesso SHA-256 del frame e del corpo, poiché sono **due layer dello stesso Program**; invece hanno finestre e byte **183 differenti**. Questa distinzione va preservata negli incroci con le etichette.

Le **otto finestre integrali da 34 byte e i relativi hash** sono in [evidence/pc2-dsp-eight-window-handoff-2026-11-13.json](../evidence/pc2-dsp-eight-window-handoff-2026-11-13.json). Non viene redistribuito un Program completo né un banco proprietario.

## Verifica indipendente

Il validatore [`tools/verify_pc2_dsp_eight_handoff.py`](../tools/verify_pc2_dsp_eight_handoff.py) è stato aggiunto per scaricare il banco ufficiale Kurzweil `GMRAM.zip`, ricostruire e decodificare i messaggi e **ricalcolare integralmente**:

1. SHA-256 del frame SysEx da Program;
2. SHA-256 del corpo Program;
3. tutti i 34 byte della finestra nel layer specificato;
4. i codici alle posizioni 183 e 199.

La pipeline genera `reports/pc2-dsp-eight-handoff-integrity.json`. Può verificare l'integrità **senza** avere copia dei dump locali dell'altro agente. L'eventuale SHA-256 del pacchetto ZIP è analizzato **separatamente** dalla verifica di frame e corpo: due ZIP potrebbero contenere lo stesso `GMRAM.mid` anche se sono stati ricompressi diversamente.

## Esito della verifica indipendente: 8/8 confermati

La pipeline [GitHub Actions n. 43513457497](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43513457497) ha **superato tutti i test** e verificato sul banco ufficiale Kurzweil `GMRAM.zip`:

- l'hash SHA-256 **dell'intero ZIP**, identico a quello riferito da PC1X Next (`51420cac4105bcef3278242621c3ac28b209f9ffee190ec41faecf5c279b3f10`);
- gli hash integrali dei **sette Program distinti** (frame SysEx e corpo decodificato);
- tutti i **34 byte delle otto finestre**, inclusi gli offset 183 e 199 dei relativi layer.

**Esito: 8/8 campioni confermati, 0 discrepanze**. Il doppio campione Elec Piano 2 layer 1/2 condivide legittimamente hash del medesimo Program. Il primo confronto automatico aveva evidenziato una differenza per Bottle Blow dovuta esclusivamente a **un errore di trascrizione dell'hash nel registro di ricerca**, non nel rapporto dell'altro agente; l'hash è stato corretto e tutte le verifiche sono poi passate.

Il report JSON `pc2-dsp-eight-handoff-integrity.json` è incluso negli artefatti del workflow. Questo conferma i **dati binari**, non l'identificazione di un algoritmo DSP.

## Cosa manca per capire gli algoritmi

Il rapporto **non** ha acquisito nomi delle funzioni DSP e parametri mostrati da PC2 Manager, e **non** ha verificato se PC2 Manager possa sostituire una funzione DSP già associata al Program. Quindi **183/199 restano byte candidati di classificazione, non identificativi di algoritmo provati**.

Il [manuale ufficiale del PC2](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf) limita l'editor **sul pannello** alla modifica dei parametri di funzioni DSP assegnate in fabbrica; ciò **non basta a stabilire** le possibilità di PC2 Manager 1.1, che va verificato nell'interfaccia.

**Prossima attività mirata per PC1X Next:**

1. Aprire PC2 Manager 1.1 e rispondere **sì/no, con schermata**, alla domanda se esista un comando per **sostituire la funzione DSP** del Program corrente. Non tentare editing diretto di byte ignoti.
2. Per gli **otto Program/layer già verificati**, annotare da schermata **nome esatto DSP1, nome esatto DSP2 e nomi di ciascun parametro**, compreso il caso di una funzione DSP a due parametri; segnalare ciò che non si riesce a vedere.
3. Assicurarsi che il Program importato in PC2 Manager sia **esattamente lo stesso oggetto del banco GM** (frame/body hash, nome, layer), anziché un preset omonimo eventualmente diverso.
4. Confrontare le etichette DSP con le coppie `183,199` e indicare **se il codice coincide in Program diversi con la stessa funzione**, **se lo stesso codice appare con funzioni differenti**, o **se resta inconclusivo**.
5. Non modificare la PC1X reale, non flashare firmware e non ripetere i dump già acquisiti.

Quando saranno disponibili le etichette dell'editor, l'analisi del codice può produrre una **tabella verificabile codice→funzione DSP** oppure smentire l'ipotesi.

[Studio statistico originale](pc2-dsp-structural-records-2026-11-13.md) · [Verifica integrità indipendente](../tools/verify_pc2_dsp_eight_handoff.py) · [Evidenza campioni](../evidence/pc2-dsp-eight-window-handoff-2026-11-13.json).
