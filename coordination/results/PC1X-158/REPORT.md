# PC1X-158 — Verifica della sorgente di avvio

La ricerca del 19 dicembre 2026 non ha individuato una fonte affidabile contenente il boot block PC1X pertinente o una specifica del passaggio dal boot block all'entry applicativa 1.01. **STOP prima del disassemblaggio.**

| Fonte consultata | Esito |
|---|---|
| [Pagina ufficiale PC1X](https://kurzweil.com/pc1x/) | Espone l'aggiornamento combinato 2.02. Il pacchetto ufficiale 1.01 già recuperato nel 153 contiene OS e preset, senza boot block attestato. |
| [Manuale PC1X, appendice A](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf#page=107) | Descrive il boot block e la convenzione di nome dei file distinti, senza specificare il contratto d'ingresso applicativo o i registri iniziali. |
| [Archivio schemi PC1X](https://www.kevinchant.com/kurzweil.html) e schemi della scheda già inventariati nel 065 | Offrono informazioni hardware e chip-select; non attestano un vettore o un passaggio software 1.01. |
| [Pagina ufficiale PC161](https://kurzweil.com/pc161/) | OS 1.01 per modello diverso, senza prova che sia boot block PC1X. |
| Archivio locale PC1X-061/063/153 e rapporti 064/065/156 | Pacchetti e immagini applicative verificati; nessun boot block 1.01 indipendente identificato. |

La prima word del pacchetto 1.01 coincide con quella esaminata nel modello 2.02, ma il passaggio dal bootloader e lo stato A5/SRAM sulla 1.01 rimangono senza fonte. Ricerca per nomi associati a boot block e vecchi aggiornamenti PC1X senza risultati pertinenti verificabili. Nessuna nuova radice, istruzione disassemblata o replay. Il prerequisito preciso è una documentazione ufficiale del contratto di avvio 1.01 o una copia verificabile e legittima del boot block PC1X, accompagnata da informazioni sufficienti a collegarlo all'entry del pacchetto.
