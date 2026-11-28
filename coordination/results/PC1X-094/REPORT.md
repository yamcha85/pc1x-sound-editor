# PC1X-094 — Grammatica dei layer compatti ed espansi

**NO-GO per una grammatica generale delle due coppie con presenza obbligatoria.** La delimitazione mediante tag nativi funziona sui tre Program confrontati, ma Classic E Piano omette sistematicamente tag richiesti dalle due regole. La stessa limitazione compare nel Program di verifica Piano & Strings. La corrispondenza esatta dei blocchi presenti resta circoscritta ai layer in cui tutti i tag preregistrati sono presenti.

| Program | Layer | Coppia 10/11 | Coppia 14/15 | Keymap principale |
|---|---:|---:|---:|---:|
| Solar Lead, derivazione | 4 | 4/4, 64/64 byte | 4/4, 64/64 byte | 4/4 |
| Classic E Piano, derivazione | 3 | 0/3 completi | 0/3 completi | 3/3 |
| Piano & Strings, verifica | 4 | 1/4 completi, 16/16 byte | 3/4 completi, 48/48 byte | 4/4 |

I risultati sono identici come conteggi nel confronto separato dei record PC2 4.00 e PC1 2.02 con il riferimento espanso PC2. I layer compatti sono delimitati dal parser nativo attraverso i tag 09 e la fine del record, prima del confronto dei gruppi DSP. I gruppi completi e distinti verificano identità e ordine per ciascun Program. Nel Classic E Piano entrambi i tag 11 e 15 mancano in tutti i tre layer, mentre 10 e 14 sono presenti. Non è stata dedotta una regola di espansione per i tag assenti.

La baseline copre, per layer, 48 byte DSP e 2 byte keymap. L'incremento potenziale è di 16 byte per ciascuna coppia completa. In Piano & Strings le coppie coprono complessivamente 64 byte su 128 possibili nei quattro layer. Questi conteggi includono tag e byte costanti, senza attribuzione semantica. Le restanti posizioni del layer espanso rimangono ignote per questa grammatica.

I controlli sul Piano & Strings rifiutano alterazione del tag e della lunghezza. La rotazione dei layer produce 0/4 gruppi DSP uguali e l'inversione endian produce 0/4 valori keymap uguali, separatamente per PC1 e PC2. Il confronto con i gruppi DSP del Program errato Solar Lead produce 0/4 corrispondenze per entrambi i modelli. Le due nuove regole non passano su tutti i layer e non si esegue una prova di reversibilità. Non sono state effettuate nuove aperture dell'editor né identificati due Program ulteriori: la generalizzazione resta limitata. OS 1.01, significato sonoro e scrivibilità restano aperti.
