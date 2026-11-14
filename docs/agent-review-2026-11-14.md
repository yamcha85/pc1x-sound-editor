# Revisione PC1X-001, 002, 003 — 14 novembre 2026

## Campo di validità
Tre task sono stati consegnati su GitHub da PC1X Next. Il coordinatore ha letto tutti i report e i manifest, verificato la coerenza degli offset dichiarati, i formati SHA-256 e la presenza delle schermate nel repository. **Non ha ricalcolato gli hash o i delta dei file PC2 originali**: sono indicati `local_only`. Nessuna misura audio o prova di scrittura di nuovi codici DSP su PC1X. L'approvazione della consegna **non** certifica un algoritmo sonoro su hardware.

## PC1X-001
Ricerca del bit relativo 227 `0x04` incompleta e correttamente documentata. A1 e C0 mostrano i medesimi controlli nelle pagine osservate, ma differiscono solo per `05→01` al relativo 227. La sequenza LOWPASS→BANDPASS→LOWPASS termina su `02` (Clipping None), invece di `05` (Medium); **non è un reset binario**. Il controllo Pad 0→6dB interessa il relativo 226 `00→01`, ma manca prova di persistenza/rollback. Il bit `0x04` rimane senza significato noto.

## PC1X-002
Con Solar Lead **Algorithm 2**, il comando DSP2 **SHAPER→DIST** corrisponde al relativo **199 `13→14`** con unico byte modificato e salvataggio/riapertura confermati dal collaboratore. Il primo ritorno a SHAPER cambia anche il relativo 227 `07→0B`; ripristinando esplicitamente Clipping, `base=ret2` è riferito byte-identico. Il cambio Algorithm 1→2 ha modificato i relativi 180 `01→02`, 183 `02→0F`, 227 `05→07`: **non** si può chiamare 180 selettore universale di algoritmo.

## PC1X-003
In Algorithm 1, quarta funzione DSP1 **PARA MID = `33`** (hex) al relativo 183, dopo salvataggio e riapertura. Il cambio DSP1 da LOWPASS `02` a PARA MID `33` modifica anche 227 `05→00`. Tornando a LOWPASS e Clipping Medium, rimane 227 `01`, quindi il reset non è byte-identico al riferimento A1.

## Decisione
Accettare i tre **deliverable** con limiti espliciti, aggiornare l'atlante a v0.13 con **55 campi candidati** (aggiunto DSP2 relativo 199), e dare priorità al **viewer read-only**. Nessun codec DSP generale, nessun invio SysEx, nessuna modifica firmware.
