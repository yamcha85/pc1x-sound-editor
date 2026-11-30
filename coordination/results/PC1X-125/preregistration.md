# PC1X-125 — Preregistrazione

Per Solar Lead, Classic E Piano e Piano & Strings, nell'ordine nativo si sceglie il primo layer con un tag 0x14 univoco e un riferimento espanso completo. Piano & Strings è riservato. La selezione precede la lettura del candidato. Si richiede l'identità di tutti gli otto byte del tag con +46..+53 nell'espanso, ancorando prima i gruppi DSP. La posizione candidata +52 corrisponde quindi a +6. Se manca un Program idoneo, la prova si arresta.

L'ingresso del compilatore deve essere riproducibile con 068/110. Dopo l'ingresso del gestore il budget è di 40 istruzioni e un chiamante. Dopo aver verificato una lettura, si confronteranno baseline, il primo codice PC2 tra 20–23 diverso dal baseline e una variazione del solo Min Rate. La previsione è che il codice Shape modifichi l'uscita candidata e che Min Rate la lasci invariata. Il resto del flusso può differire. Il confronto non assegna etichette musicali alla PC1X.
