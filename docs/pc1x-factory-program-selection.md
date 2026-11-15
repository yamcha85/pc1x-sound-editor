# PC1X Sound Creator — selezione prudente dei Program factory (C-PC1X-006)

15 novembre 2026 · **research-only, nessuna patch o suono verificato**.

## Regola di scelta

Un riferimento testuale o artistico non identifica automaticamente un Program. Estrarre prima le proprietà percepite (attacco, decadimento, brillantezza, movimento, espressività, ambiente, registro), scegliere la famiglia prevalente, poi usare il Program factory **come candidato da ascoltare e confrontare**, non come corrispondenza dimostrata. Se il riferimento mescola famiglie, restituire più candidati e dichiarare che la stratificazione interna non è provata. Non generare ID keymap, byte, CC o valori profondi per analogia.

## Candidati documentati, non classifiche di qualità sonora

| Famiglia | Primary Bank 0 | Controlli descritti nel manuale | Fonte manuale | Verifica richiesta |
|---|---|---|---|---|
| Lead | 080 Solar Lead | Knob C filtro LP, Knob D risonanza, MW/pressione vibrato | Appendice C p. C-12 | OS, preset presente, risposta audio e controller |
| Pad | 088 Rez Aah Pad | Knob C filtro, Knob D LFO rate, SW2 release, pressione swell layer 3 | C-13 | layer, inviluppi e audio |
| Piano | 000 Stereo Grand | Knob A/B FX mix, Knob D vibrato rate, SW4 vibrato | C-1 | keymap/stereo, dinamica e audio |
| Organo | 050 Prog Rocker's B | Knob C Perc XFade, SW4 rotary, MW rotary speed | C-9 | rotary/FX e audio |
| Basso | 084 Groove Bass | Knob C filtro, Knob D risonanza, SW2 release, SW4 layer ottava | C-13 | registro, layer e audio |
| Archi | 064 Lyrical Strings | Knob C brightness, SW4 envelope, MW attack switch | C-10 | dinamica, inviluppo e audio |

**Provenienza:** inventario PC1X-033, `docs/pc1x-sound-capability-inventory.md`, che attribuisce le assegnazioni al *PC1 Musician's Guide Rev. B ver.4*, Primary Bank 0, appendice C. Il manuale è stato consultato dall'esecutore e non è riprodotto qui; questa attività non ne ha ricalcolato l'hash né verificato la presenza di ciascun preset sulla PC1X dell'utente. I nomi/numero sono **DOCUMENTED_PC1X** (riportati dall'inventario), non DEVICE_PC1X. Le assegnazioni possono dipendere dal Program e non sono equivalenti a editing profondo.

## Procedura decisionale conservativa

1. Annotare il brief originale, provenienza (testo o audio realmente analizzato), famiglia e 3–5 obiettivi percepibili. Non dichiarare ascolto di audio non acquisito.
2. Cercare in tabella il candidato coerente per funzione timbrica; se nessuno è coerente, restituire `no_verified_candidate` anziché inventarne uno. Il numero del Program non è un punteggio.
3. Separare **preset documentato**, **controller documentato** e **ipotesi sonora**. Non associare valori o CC aggiuntivi senza fonte contestuale.
4. Produrre una scheda `research_only`: nome, bank, Program, pagina, obiettivi, incertezze, piano di confronto e necessità di conferma su modello/OS. Nessun SysEx o file installabile.
5. Per la validazione futura: selezione manuale sul dispositivo **solo previa autorizzazione specifica**, registrazione lecita di note e velocity comparabili, valutazione con `docs/pc1x-audio-evaluation-rubric.md` se disponibile; annotare limiti, condizioni e risultati effettivi.

## Esempi di applicazione (ipotesi, non ascolti)

- «Lead brillante con vibrato espressivo»: **080 Solar Lead**, perché la famiglia e i controller descritti sono pertinenti. La somiglianza col riferimento resta da verificare.
- «Pad vocale lento ed evolutivo»: **088 Rez Aah Pad** come candidato, ma tempi di inviluppo e compatibilità deep editing sono sconosciuti.
- «Piano percussivo naturale»: **000 Stereo Grand** come punto di partenza; nessuna affermazione sulla qualità timbrica senza ascolto.
- «Timbro ibrido piano e pad»: **000 + 088** come due candidati separati, **non** un Program multilayer già realizzato.

## Guardrail e gap

Allowlist generale editing **0/56**. I due byte OS1.01 del singolo Solar Lead sono osservazioni precedentemente riferite, non autorizzano generalizzazioni; OS2.02 non verificato. PC1X-034 A/B PC2 è bloccato da accesso desktop; anche un suo eventuale successo non proverebbe il comportamento PC1X. Mancano test su dispositivo reale, audio, controller e corrispondenza con Sound ROM. Il Sound Creator deve mantenere un percorso research-only finché questi gap non sono risolti.

Riferimenti: [inventario](pc1x-sound-capability-inventory.md), [matrice](pc1x-timbre-capability-matrix.md), [missione](SOUND-DESIGN-MISSION.md), [allowlist](android-edit-allowlist-evidence.md), [report PC1X-033](../coordination/results/PC1X-033/REPORT.md).
