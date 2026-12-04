# PC1X-129 — Primo trasferimento del blocco LFO1 durante Note On

**GO circoscritto alla copia nella voce su OS 2.02.** In sei replay ordinari, il callback Note On copia il puntatore lungo del blocco LFO compilato nella memoria scratch della voce. Fase ruotata e word trasformata sono copiate insieme, con una sola lettura e una sola scrittura a 32 bit. Per gli otto byte complessivi, gli eventi di provenienza coincidono con i tre writer del compilatore. [Grafo, larghezze e risultati](graph.md).

La compilazione completa del layer pubblica la radice con una scrittura lunga nell'oggetto Program. Note On legge la stessa cella e preleva dal flusso il callback iniziale del layer, conservando i writer. Il dispatcher legge poi la word lunga a inizio blocco LFO e usa il valore come target del callback che esegue le copie. Il fetch è legato alla posizione e al writer effettivi. Prima del callback non sono emersi accessi sovrapposti alle tre celle. Un callee intermedio, già presente nel percorso PC1X-068, ritorna tramite i quattro byte scritti sullo stack dalla sua chiamata.

Su Solar Lead, Shape 20→21 a fase zero cambia puntatore e word. Phase 0→1 a Shape 20 cambia entrambe le word e conserva il puntatore. Il controllo Min Rate conserva i tre valori copiati. Piano & Strings conferma le due predizioni riservate 0/0 e 20/1. Il Program era già esposto per geometria e compilazione. Il controllo sintetico ha mantenuto uguale il puntatore copiato, ma il predicato di provenienza ha rilevato il writer sostitutivo. Il controllo statico ha respinto un secondo blocco con lo stesso indirizzo di callback.

## Verifica e perimetro

Verificati 37 riferimenti a input e artefatti nei manifest 068/110/125/126/128, inclusi 20 riferimenti locali. Le sette condizioni distinte hanno eseguito 69 istruzioni complessive nella finestra del primo callback. Un tentativo preliminare della stessa baseline si è arrestato all'ingresso del callback, prima di eseguirne istruzioni. Il selettore della traccia assumeva un unico fetch del dispatcher. È stato corretto per identificare l'ultimo fetch immediatamente precedente al salto già ancorato. Le condizioni e le predizioni sono rimaste quelle preregistrate.

La memoria della voce è quella scratch del modello. Il replay si arresta alle prime copie. Il ruolo del puntatore dopo il trasferimento, l'aggiornamento periodico, il comportamento audio e OS 1.01 restano aperti. Il comando, l'esito del gate locale e il commit verificato sono nel [manifest](manifest.json). [Preregistrazione](preregistration.md).
