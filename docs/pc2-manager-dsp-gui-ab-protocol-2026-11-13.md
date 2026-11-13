# PC2 Manager 1.1: selezione DSP da GUI, salvataggio non verificato e import GM bloccato

> **Aggiornamento successivo del 13/11/2026 — esperimento A/B valido:** PC1X Next ha stabilizzato il salvataggio normalizzato e isolato il selettore DSP1 relativo **183**, con **`02=2POLE LOWPASS`** e **`03=BANDPASS FILT`**, persistente dopo la riapertura. Il ritorno C non è byte-identico ad A1 perché il **relativo 227** è cambiato `05→01` e resta ignoto. La descrizione seguente riguarda il **precedente esperimento non valido** e va letta insieme al [nuovo rapporto A/B/C](pc2-manager-dsp1-ab-c-2026-11-13.md).


**Data:** 13 novembre 2026 · **Fonte:** README (7).md di PC1X Next · **Stato:** `EDITOR_PC2` preliminare; **nessuna nuova mappatura binaria** e **nessuna prova PC1X**.

## Avanzamento dimostrato dall'altro agente

Nel laboratorio isolato Wine `pc2-lab-isolated`, con networking disattivato e MIDI simulato, il collaboratore ha aperto **Solar Lead, layer 1**, all'interno di **Internal.pc2** di PC2 Manager 1.1 (non GMRAM ufficiale).

Nell'editor è presente un menu DSP che offre **2POLE LOWPASS**, **BANDPASS FILT** e altre voci. Selezionando **BANDPASS FILT**, **la pagina grafica modifica il nome della funzione DSP**. Il README cita screenshot locali `editor-dsp-menu.png` e `editor-dsp-bandpass.png`, non allegati come immagini a questo repository. Questo chiarisce che **PC2 Manager espone una scelta di funzione DSP**, mentre il manuale ufficiale PC2 pone restrizioni sull'editor **del pannello dello strumento**, che è una cosa diversa.

**Cosa non dimostra:** non abbiamo un salvataggio persistente con byte alterati isolabili; non possiamo chiamare i byte relativi **183 e 199** identificativi di algoritmo. Non c'è verifica acustica o di scrittura su PC1X.

## Il primo esperimento A/B non è valido

Il collaboratore ha identificato tre problemi:

1. Le prime copie catturate come A/B risultavano **identiche all'archivio originale**, senza isolare la modifica DSP.
2. In seguito un file appariva **normalizzato**, per cui la differenza includeva cambiamenti non attribuibili con certezza alla sola funzione DSP.
3. Il ritorno grafico a **2POLE LOWPASS** mostrava **Clipping None**, mentre il riferimento riportava **Clipping Medium**: manca prova di ritorno esatto all'intero stato precedente. Inoltre il file distinto del rollback non è stato acquisito/verificato.

**Conclusione:** non usare questi file per dedurre offset di funzione DSP; non dichiarare il rollback byte-identico. Anche con cambi validi, un DSP che cambia funzione potrebbe aggiornare correttamente molteplici parametri dipendenti: **nessun obbligo a una sola differenza di byte**.

## Importazione GM: limitazione concreta

Il banco ufficiale è **GMRAM.mid** (contenuto in `GMRAM.zip`). La finestra **Open** del Manager accetta `PC2 File (*.pc2)`, mentre **Import** accetta `K2X00 File (*.krz, *.k25, *.k26)`. Il tentativo di aprire direttamente `.mid` **non ha reso visibile il banco**. L'attuale dispositivo MIDI fittizio **scarta l'output e non alimenta l'ingresso MIDI con i frame del banco**. Il rapporto cita schermate `editor-open-pc2.png` e `editor-import-k2x00.png` non presenti qui in forma visualizzabile.

Non affermare che **sia impossibile** importare GMRAM in PC2 Manager: non sono ancora stati esplorati e verificati un **ingresso MIDI virtuale** capace di fornire i SysEx originali oppure un **importatore nativo .pc2** appropriato. Non convertire/iniettare dati nel formato proprietario `.pc2` senza una specifica valida.

Le precedenti **otto finestre GM e sette Program distinti** sono già state **verificate indipendentemente** contro il banco ufficiale, frame/corpo/hash del ZIP inclusi: [pipeline 43513457497](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43513457497). **Non serve ripetere l'estrazione binaria.** Nelle nuove prove **zero** degli otto casi è stato associato a un nome funzione DSP in PC2 Manager.

## Nuovo esperimento prioritario: salvataggio A/B/C riproducibile da GUI

Lavorare **solo su una copia** di `Internal.pc2` in ambiente isolato. Nessuna tastiera PC1X, nessun SysEx verso hardware.

**Fase A: stabilizzare il riferimento dopo l'eventuale normalizzazione**

1. Aprire la copia in PC2 Manager, navigare a Solar Lead layer 1, annotare **tutti i controlli visibili** della pagina DSP, incluso **Clipping Medium** e il nome **2POLE LOWPASS**.
2. Salvare via GUI la copia con percorso **esplicito e distinto** (`A0`), chiudere completamente il Manager, **riaprire proprio `A0`** e verificare dal nome funzione e dai controlli che lo stato sia persistito.
3. Salvare senza modifiche un altro riferimento `A1`; verificare esattamente **percorso, dimensione, timestamp e hash** dei due file. Se `A0` e `A1` non sono uguali, cercare la causa della normalizzazione prima di dedurre offset; se esistono wrapper variabili, tentare un confronto del **corpo Program decodificato** anziché del contenitore intero.

**Fase B: una modifica DSP reale e persistente**

4. Partire dal **riferimento stabile A1**, senza più modificarne il file. In PC2 Manager cambiare **solo** la funzione da **2POLE LOWPASS** a **BANDPASS FILT**; annotare eventuali modifiche UI automatiche (non interpretarle come errori).
5. Salvare come `B` con **percorso diverso**, chiudere e riaprire **B**. Confermare a schermo che **BANDPASS FILT** sia ancora selezionato.
6. Confrontare **A1 vs B** sull'intero file e, se possibile, sul corpo Solar Lead. Registrare *tutti* i byte diversi, anche se più di uno. Un file B uguale ad A1 non dimostra salvataggio: verificare path, target Program e commit del comando Save.

**Fase C: ritorno esatto al riferimento**

7. Ripartire da `B`, rimettere **2POLE LOWPASS** e riportare anche **Clipping a Medium** e ogni altro parametro visibile originale. Salvare come `C`, chiudere, riaprire e verificare la pagina.
8. Confrontare **C vs A1** sull'intero Program decodificato; se cambia qualche byte, **segnalare esplicitamente la non reversibilità o dipendenza non identificata**, senza dichiarare rollback riuscito. Ripetere la sequenza da copia pulita soltanto se il salvataggio è stabile e il confronto è interpretabile.

**Consegna necessaria:** breve README con percorsi e SHA-256 **A0/A1/B/C**, schermate degli stati dopo la riapertura, elenco byte cambiati in **A1→B** e **B→C**, eventuali differenze automatiche di altri controlli e spiegazione se la GUI riscrive o normalizza il file. Non inviare screenshot come link relativi a file non consegnati; allegare immagini o fornire descrizioni leggibili.

## Fase successiva, separata

**Solo dopo un A/B persistente**, affrontare l'ingresso GM: documentare i comandi MIDI Receive nel Manager, enumerazione reale delle porte su Wine/ALSA e possibilità di fornire in ingresso **frame GM PC2 originali** da porta **virtuale isolata**. Non assumere che una porta fittizia che scarta output equivalga a un loopback MIDI. Se non è realizzabile, fermarsi con diagnosi e non inventare una conversione `.mid`→`.pc2`.

[Metadati nuova osservazione](../evidence/pc2-manager-dsp-gui-persistence-blocker-2026-11-13.json) · [Finestre GM già verificate](pc2-dsp-eight-window-handoff-2026-11-13.md).
