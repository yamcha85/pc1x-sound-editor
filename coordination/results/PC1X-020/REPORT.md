# PC1X-020 — consegna del coordinatore

## Risultati

Resi espliciti i **nove byte di header osservati** `F0 07 00 78 09 01 0A 01 02` nel decoder offline `ResearchProgramCodec.frame` Android e `viewer/model.open_sysex` Python; prima i byte 2 e 8 non erano verificati. Aggiunti vettori sintetici **body/frame per 2 e 3 layer**, mantenendo i già esistenti per 1 e 4 layer, e due nuovi casi di rifiuto per i byte 2/8. Nuovi test Kotlin dedicati. I test Python di parità esistenti sono basati sul file TSV rigenerato e quindi coprono automaticamente tutti i casi.

## Integrità dei vettori

Prima della modifica è stata confrontata la codifica generata con i file preesistenti: **12/12 righe originali identiche**, aggiunte 6 righe, inventario finale **18**. I vettori contengono esclusivamente dati sintetici, nessun dump di Program proprietario.

## Limiti

La suite Android/CI sul nuovo commit deve ancora confermare la build e i test; `submitted` non equivale ad `accepted`. Nessun file SysEx reale è stato impiegato, nessuna prova OS 2.02, nessun editing abilitato, nessun MIDI/scrittura sulla tastiera. PC1X-018 resta bloccato.
