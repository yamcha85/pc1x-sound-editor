# PC1X-003 — quarta funzione DSP1 (priorità 3)

**Executor:** PC1X Next · **Solo PC2 Manager GUI offline**.

## Contesto

Su Solar Lead Natural ON sono stati osservati, dal menu DSP1: `02 = 2POLE LOWPASS`, `03 = BANDPASS FILT`, `04 = NOTCH FILTER`. L'edit LOWPASS→NOTCH ha cambiato **anche** il byte relativo 227 associato al contesto Clipping. I codici restanti del corpus GM **non sono calibrati**.

## Prova

1. Ripartire da un **A1** normalizzato, salvato/riaperto e verificato. Annotare lo stato della GUI e SHA dell'intero file.
2. Selezionare **una sola quarta funzione DSP1** effettivamente presente nel menu (riportare il nome reale, mai inventarlo). Salvare in una copia nuova e riaprire, verificando che l'etichetta resti identica.
3. Confrontare tutti gli 82.752 byte del contenitore, elencando ogni offset e il corrispondente offset relativo layer (quando riconducibile). Considerare modifiche automatiche ai parametri, compreso il relativo 227.
4. Tornare alla selezione originale solo se la GUI lo consente; verificare e riportare se il rollback è byte-identico.
5. Non assumere enum globale basandosi su un caso. Se GUI o salvataggio bloccano l'esperimento, documentare il fallimento.

## Consegnabili

`coordination/results/PC1X-003/REPORT.md`, `manifest.json` e screenshot/hash/diff consentiti; esplicitare `EDITOR_PC2` e **nessuna prova PC1X hardware**.

**Accettazione:** una quarta etichetta persistente correlata a tutte le variazioni raw, oppure limite motivato. Nessuna patch binaria diretta.
