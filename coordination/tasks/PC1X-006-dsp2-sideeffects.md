# PC1X-006 — DSP2 / Clipping: side effects e ripristino

**Priorità 3 · Solo PC2 Manager offline**

PC1X-002, Solar Lead Algorithm2, ha isolato DSP2 rel199 **SHAPER `13`→DIST `14`**. Tornando a SHAPER è variato anche il relativo 227 `07→0B`; solo ripristinando manualmente Clipping si è recuperato il riferimento.

1. Riparti da `base` stabile e riaperto (Algorithm2, SHAPER), annota Clipping e parametri DSP2 visibili.
2. Ripeti SHAPER→DIST→SHAPER, documentando **quando** la GUI modifica Clipping e quali controlli l'utente deve ripristinare per ottenere esattamente `base`.
3. Se c'è una terza funzione DSP2 selezionabile realmente, prova una variante isolata con salvataggio/riapertura e diff completo; altrimenti dichiara il limite, senza creare codici ipotetici.
4. Se tocchi Algorithm 1/2, ricorda che il precedente cambio ha variato relativi **180,183,227**: nessun algoritmo di decodifica universale può essere inferito dal relativo 180 soltanto.
5. Consegna `coordination/results/PC1X-006/REPORT.md`, `manifest.json` e screenshot ammissibili. Nessuna scrittura hardware e nessuna modifica firmware.
