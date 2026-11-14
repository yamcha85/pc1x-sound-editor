# PC1X-002 — selettore DSP2 e nomi funzione (priorità 2)

**Executor:** PC1X Next · **Indipendente da PC1X-001** · **Solo GUI PC2, nessun hardware**.

## Contesto

Nel corpus ufficiale PC2 si vedono record ripetuti distanziati di 16 byte: relativi 182=`50`, 198=`51`, 214=`52`; il byte relativo **199** assume 13 valori diversi ma **non è provato come ID di algoritmo DSP2**. Vedi [studio strutturale](../../docs/pc2-dsp-structural-records-2026-11-13.md). In DSP1 relativo 183 i codici `02`, `03`, `04` sono invece osservati su un solo Program nell'editor.

## Cosa fare

1. Individuare nell'interfaccia PC2 Manager la pagina **DSP2** del Solar Lead layer 1, partendo da una copia normalizzata stabile e documentando algoritmo/controlli esposti. Non confondere DSP1 e DSP2.
2. Se la GUI consente il cambio funzione DSP2, eseguire una sola variazione A/B rispetto alla baseline, salvare, riaprire, diff completo e rollback. Annotare i valori del relativo 199 e di **tutti** gli altri byte cambiati, senza aspettarsi che un selettore corrisponda a un singolo byte.
3. Se la sostituzione non è permessa, leggere **al massimo 3** Program/layer PC2 ufficiali già presenti e correlare *nomi visibili* DSP2 a byte relativi 198–215 di estratti esistenti, senza inventare ID. Esempi e shortlist nel rapporto strutturale.
4. Separare nomi di algoritmi, nomi di parametri e dati raw. Non riutilizzare decoder DSP1 come DSP2 senza prova.

## Consegnabili

`coordination/results/PC1X-002/REPORT.md`, `manifest.json`, screenshot/hash/diff ammessi e note su eventuali limiti della GUI; `hardware_tested=false`.

**Accettazione:** almeno una correlazione isolata salvata/riaperta, oppure un blocco GUI chiaramente documentato con i nomi verificati disponibili. Non toccare firmware o PC1X.
