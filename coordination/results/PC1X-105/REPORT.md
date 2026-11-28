# PC1X-105 — Recupero della copia degli holdout

**NO-GO al controllo preliminare.** La copia first.pc2 è presente, misura 84.020 byte e corrisponde allo SHA-256 fissato. Il parser utilizzato in PC1X-087 richiede un nome univoco delimitato e un ID seguito dal record successivo. Solo Grand Piano soddisfa questi controlli, ha due layer e i due gruppi DSP coincidono con il record PC2 compatto nell'ordine.

Per Stereo Grand il nome completo terminato da zero compare **zero volte** nella copia. Il parser non può quindi delimitare quel Program e la sua identità resta non verificata. Nella sessione precedente il nome scelto nel dialogo di salvataggio era stato concatenato con quello sorgente. La copia locale esaminata è identificata dal proprio hash e non è stata riscritta.

La scheda richiede entrambi i Program delimitati prima del tentativo di riapertura. Nessuna riapertura o nuova copia è stata eseguita e le predizioni sui nuovi holdout non sono state valutate. Il blocco preciso è una copia salvata che non soddisfa il controllo del nome Stereo Grand. L'eventuale causa a livello di interfaccia o serializzazione resta ignota.
