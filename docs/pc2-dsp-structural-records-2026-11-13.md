# Ricerca strutturale DSP PC2: tre record e shortlist per l'editor

**13 novembre 2026** · Ricerca **STAT_PC2** su **128 Program** del banco ufficiale `GMRAM.zip`, ricostruiti in **293 layer da 232 byte**. Non è stato usato il PC1X né modificato alcun Program; il rapporto esporta solo conteggi e metadati, non binari proprietari.

## Scoperta: marcatori strutturali distanziati di 16 byte

La scansione indipendente di [`tools/profile_pc2_dsp_structural_windows.py`](../tools/profile_pc2_dsp_structural_windows.py) ha trovato i seguenti valori **identici in tutti i 293 layer**:

| Byte relativo al layer | Raw hex | Numero di occorrenze |
|---:|---:|---:|
| **182** | **50** | **293/293** |
| **198** | **51** | **293/293** |
| **214** | **52** | **293/293** |
| **215** | **01** | **293/293** |

I byte **182, 198, 214** sono distanziati di **16 byte** e hanno i valori consecutivi `50/51/52`: indizio riproducibile di **tre blocchi/record**. Non ne conosciamo il significato: **non chiamarli ancora algoritmi DSP**.

Inoltre:
- Il byte relativo **183** immediatamente dopo `50` assume **19 valori distinti**, il più frequente è `02` (**103/293**).
- Il byte relativo **199** immediatamente dopo `51` assume **13 valori distinti**, il più frequente è `3C` (**143/293**).
- Il byte relativo **215** dopo `52` è sempre `01`.

Le posizioni **183** e **199** sono quindi buone **variabili di classificazione** da confrontare con i nomi delle funzioni DSP nei Program PC2; **non è stato dimostrato che codifichino ID DSP o algoritmi**. I loro offset candidati nel primo layer di Solar Lead PC1X OS dichiarato 1.01 sarebbero rispettivamente **473** e **489**, ma la validità semantica non è stata provata; evitare una trasformazione `+96` universale per altri formati e Program.

## Finestre di 16 byte: correlazione da investigare

Le precedenti prove isolate di PC2 Manager hanno già stabilito questi offset relativi di **Source 1**:

| Pagina editor osservata | Relative Source 1 | Finestra statistica usata |
|---|---:|---|
| Pitch | 172 | 166–181 |
| Frequency (2POLE LOWPASS) DSP1 | 188 | 182–197 |
| Eventuale secondo blocco | **204** (*solo ipotesi*) | 198–213 |
| Amplification (FINAL AMP) | 220 | 214–229 |

La progressione a passo **16** rende **204** un punto interessante da ispezionare, ma **nessuno l'ha isolato nell'editor**, quindi non chiamarlo `DSP2 Source1`. Nel banco GM il byte 204 ha **13 valori distinti**, fra cui `00`, `79`, `7A` e `70`; la somiglianza ai codici di sorgente già osservati non è una prova sufficiente.

Anche le posizioni 183 e 199 potrebbero contenere ID di parametri, costanti interne o altro: la sola frequenza dei valori non determina la loro funzione.

## Attenzione: limite ufficiale del PC2

Il [manuale ufficiale Kurzweil PC2, *Musician's Guide*](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf) ai capitoli 4 e 5 (**pagine stampate 4-10 e 5-2**) spiega che:
- Il **Program Editor del pannello del PC2** modifica i **valori** delle funzioni DSP assegnate in fabbrica al Program, ma **non permette di cambiarne le funzioni DSP**;
- Ogni layer del PC2 ha **due parametri DSP**: talvolta uno per ciascuna di due funzioni separate, talvolta due per un'unica funzione.

Questo limite riguarda **l'editor integrato del PC2**, non prova in assoluto che il software **PC2 Manager 1.1** non consenta una sostituzione, che i byte non siano memorizzati oppure che la PC1X rispetti gli stessi vincoli. **Non prendere caratteristiche del PC3 Dynamic VAST come prova di funzionalità PC1X/PC2**.

## Shortlist dei Program ufficiali per una prova senza modifica binaria

L'analisi ha selezionato Program/layer esistenti con **coppie diverse di valori** ai byte relativi **183 e 199**, ideali per confrontare i loro nomi DSP nell'editor:

| Program ufficiale PC2 GM | Layer | Byte rel. 183 | Byte rel. 199 |
|---|---:|---|---|
| Gtr Harmonics | 1 | `02` | `3C` |
| Elec Piano 2 | 2 | `02` | `0F` |
| Elec Piano 2 | 1 | `10` | `0F` |
| Fretless Bass | 2 | `13` | `0F` |
| Bottle Blow | 2 | `03` | `3C` |
| Flute | 2 | `3D` | `3C` |
| Glockenspiel | 1 | `0F` | `22` |
| Grand Piano | 2 | `05` | `3C` |

Questi nomi e numeri di layer provengono dai **Program decodificati del banco GM ufficiale**. Non si presume che tali Program siano già disponibili nel software PC2 Manager locale dell'altro agente: se non lo sono, occorre prima importarli/leggerli dal banco ufficiale in modo non distruttivo. Può essere sufficiente **leggere** le etichette DSP, senza alcuna modifica.

Per ciascuna coppia occorre unire **nome Program + numero layer + nome delle due funzioni DSP e dei loro parametri**. Se una funzione contiene due parametri, annotarlo esplicitamente. Da quelle etichette sarà possibile verificare se `183/199` correlino con funzione, tipo di parametro, layout o niente di tutto questo.

## Handoff per PC1X Next

1. **Verifica rapida dell'interfaccia:** PC2 Manager 1.1 consente davvero di **sostituire la funzione DSP** o solo di modificarne i controlli? Documentare con schermata e nome della pagina. Non tentare manipolazioni binarie per aggirare i limiti.
2. **Se la sostituzione non è possibile:** aprire almeno **sei** dei Program/layer della shortlist; annotare etichette **DSP1/DSP2** e parametri visualizzati, senza modificare i Program. Dove possibile riferire versione/hash del Program esaminato e confrontare i byte relativi 182–215 con lo stesso oggetto decodificato.
3. **Se il software permette effettivamente la sostituzione:** eseguire **una sola prova reversibile** con salvataggio A/B, determinando tutti i byte cambiati e ritorno al riferimento, e fermarsi se cambiano dipendenze inattese. Nessun hardware PC1X.
4. Non chiamare i campi `183/199` algoritmi confermati e non estendere il mapping `+96` oltre il caso Solar Lead verificato. I raw restano nel progetto locale del collaboratore.

## Stato della prova

L'analisi è stata eseguita con successo in [GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43488322201) ed è accompagnata dai [test strutturali](../tests/test_pc2_dsp_structural_windows.py).

La statistica è una scoperta **STAT_PC2** indipendente; l'associazione fra valori raw e nomi DSP tramite il collaboratore è ancora **non disponibile**. **Nessun DEVICE_PC1X** è stato eseguito per i nuovi byte. Lo studio PC1X OS 2.02 rimane separato.

[Risultati e casi campione in JSON](../evidence/pc2-dsp-record-structure-2026-11-13.json) · [Script di profilazione](../tools/profile_pc2_dsp_structural_windows.py).
