# PC1X-001 — esito parziale: bit 0x04 non identificato

Ambiente EDITOR_PC2: PC2 Manager 1.1, Wine in contenitore isolato `network=none`, MIDI simulato; Solar Lead layer 1, Natural ON. Nessun collegamento o prova hardware PC1X. I valori e le conclusioni riguardano il solo editor PC2. I binari `.pc2` sono locali e non pubblicati; manifest e screenshot sono consegnati.

## Confronto dei riferimenti

A1 e C0, entrambi riaperti, mostrano `2POLE LOWPASS`, `Clipping Medium` e gli stessi controlli visibili nella pagina DSP1, nel blocco Amplification e nella Page2. I rispettivi screenshot sono `A1-dsp.png`, `C0-dsp.png`, `A1-amp.png`, `C0-amp.png`, `A1-page2.png`, `C0-page2.png`. Non si afferma che siano stati esaminati tutti i sottomenu. Il confronto integrale dei file da 82752 byte rileva una sola differenza, offset file 50795 / corpo PC2 421 / relativo layer 227: `05 → 01`. Il significato del bit `04` resta sconosciuto.

Un controllo diverso da Clipping, `Amplification / Pad`, inizialmente mostra `0 dB` in entrambi. In una prova esplorativa GUI su A1 è stato cambiato da `0 dB` a `6 dB` (`pad6-edit.png`) e salvato. Il confronto integrale A1→pad6 mostra un solo cambiamento al file 50794 / corpo 420 / relativo layer 226: `00 → 01`; il relativo 227 resta `05`. Il campione non è stato riaperto né ripristinato, quindi è una pista preliminare e non una prova completa del controllo Pad. Non è stato trovato un controllo che isoli `0x04`.

## Sequenza LOWPASS → BANDPASS → LOWPASS

A1 riaperto: LOWPASS, Clipping Medium. B è il precedente salvataggio e riapertura BANDPASS ottenuto da A1; la pagina DSP1 BANDPASS non mostra Clipping. B è stato riaperto e il solo selettore DSP1 portato a LOWPASS, senza toccare Clipping: la GUI ha mostrato **Clipping None**. Il nuovo file `sequence`, salvato, chiuso e riaperto, continua a mostrare LOWPASS e None (`sequence-reopen.png`).

| Confronto completo | File zero-based | Corpo PC2 | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| A1 → B | 50751 | 377 | 183 | `02 → 03` |
| B → sequence | 50751 | 377 | 183 | `03 → 02` |
| B → sequence | 50795 | 421 | 227 | `05 → 02` |
| A1 → sequence | 50795 | 421 | 227 | `05 → 02` |

`sequence` è byte-identico al precedente C1 (LOWPASS, None), SHA-256 `dac28d81c1ef83dc28e71a3235735ac949c3e41c206eb1a7fe8c150c711a67dc`. La sequenza non è un rollback binario: il bit `04` e il valore di Clipping variano insieme. La prova non identifica il significato del bit.

## Limiti e prossima verifica

Esito **submitted parziale**: nessun controllo diverso da Clipping è stato dimostrato capace di isolare il bit, e la ricerca dei controlli non è esaustiva. Occorre una prova GUI con salvataggio, riapertura e ritorno identico per ogni ulteriore candidato. Nessuna interpretazione del bit va promossa nell'atlante come certa. Il manifest contiene hash, dimensioni e tutti i diff calcolati localmente; gli originali `.pc2` restano `local_only`, per cui chi non vi accede può verificare soltanto i metadati e gli screenshot pubblicati.
