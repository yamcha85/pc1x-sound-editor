# PC1X Sound Creator — matrice timbrica iniziale (C-PC1X-003)

**Data 15/11/2026 · Stato: pianificazione evidence-based, NON Program editabili.**

Scopo: tradurre richieste timbriche **di qualsiasi artista/brano** nelle leve che la PC1X potrebbe avere a disposizione, separando conoscenza tecnica da prova di controllo diretto. Il risultato audio è sempre generato dalla **PC1X interna**. Un preset originale richiede conferme sulla specifica PC1X, non solo sul PC2 Manager.

## Limite attuale comune

L'atlante v0.14 elenca 56 campi *candidati* e la matrice PC1X-019 concede **0/56 edit generici**. Sul PC1X OS 1.01 esistono **due variazioni isolate e riferite** di byte (keymap candidato 453, filtro candidato 474) in un solo Solar Lead. Nessuna delle combinazioni descritte qui è stata misurata acusticamente sulla PC1X né costituisce autorizzazione a creare/esportare un Program.

### Matrice per famiglie

| Famiglia richiesta | Obiettivo percettivo da misurare | Program/risorse da verificare nella PC1X | Parametri candidati più utili | Primo risultato sicuro | Prova mancante per editor profondo |
|---|---|---|---|---|---|
| **Lead solista** | attacco deciso, formanti/brillantezza, aggressività, vibrato, aftertouch, articolazione | Program lead di fabbrica, keymap e fino a quattro layer se applicabili | Keymap, Filter Coarse, DSP1/DSP2, LFO, Pitch Source1/2, Amp Env, FX | Ricetta di selezione Program e controlli MIDI già documentati per il Program scelto; nessun Program modificato | keymap reale e gamma, filtro e DSP isolati sul dispositivo, controller/aftertouch e contesto |
| **Pad/ambient** | attacco e release lenti, evoluzione, spazio, sustain, dinamica accordi | Program pad e waveforms ROM, layer disponibili, polifonia effettiva | AmpEnv Attack/Release, LFO1/2, filter modulation, FX, stereo | Scelta Program di base e descrizione di controller/FX già disponibili; niente invio | envelope scale e modulation routing su PC1X, polifonia e FX con audio |
| **Piano acustico/elettrico** | attacco percussivo, risposta velocity, decadimento, differenze lungo tastiera, chorus/delay | keymap/preset piano ROM; eventuale modalità stereo ed espansioni da verificare | keymap, stereo mask, Env, AmpPad, FX | Partire da Program piano di fabbrica senza alterare campioni | scala velocity, stereo, keymap e compatibilità DSP/ROM PC1X |
| **Organo** | sustain stabile, attacco rapido, vibrato/rotary, registri e espressività | Program organo già in ROM/Setup, eventuali effetti disponibili | DSP/FX, LFO depth/rate, amp envelope, controller | Preset organo esistente e controlli riconosciuti nella sua documentazione | routing effetti/rotary e parametri specifici sul Program reale |
| **Basso synth/acustico** | transienti, corpo nel registro basso, articolazione, distorsione moderata, monofonia | Program di basso factory e relative keymap | filter coarse/source1, amp env, DSP shaper/dist, pitch modulation | Scelta Program più vicino, verifica live dei controller per quel Program | scala filtro, algoritmo, keymap e comportamento register/velocity |
| **Archi e brass** | swell, articolazione, espressività, corpo e legato, release | Program Strings/Brass factory, combinazioni layer, polyphony | Attack/Release, Filter/ Amp Source1/2, FX, FUN | Scelta factory preset e descrizione dei layer candidati | significato envelope/FUN e range PC1X in quel Program |
| **Ibrido/split/layer** | due caratteri e zone esecutive, bilanciamento, suonabilità su 88 tasti | Program diversi e Setup / zone MIDI app esistenti | Program/bank, regioni di tastiera, controller, volume e FX | **Setup/zone lato tablet**, senza presumere una nuova struttura di Program interna | compatibilità su PC1X, latenza, Local Control, registri e utilizzo voci |
| **FX/texture/sperimentale** | suono non convenzionale, movimento armonico, sporcatura, spazialità | keymap FX factory e DSP disponibili nella ROM/engine | DSP1/DSP2, LFO/FUN, Depth, AmpPad, Clipping rel227, FX | Confronto su Program factory e piano di A/B offline PC2 | struttura dell'algoritmo, side effect DSP, bit 0x04 del rel227 ancora ignoto |

La parola **candidato** non conferisce permesso di scrittura. Un parametro come `dsp2_function_selector_candidate` è stato studiato in PC2 Manager (es. SHAPER/DIST), **non verificato** come comando generalizzato della PC1X.

## Priorità scientifiche per ottenere veri risultati musicali

1. **Keymap/sorgenti ROM:** cosa è disponibile per ogni famiglia timbrica, quali IDs e combinazioni sono effettivamente richiamabili da User Program.
2. **Filtro e scala:** controllo valore→frequenza o risposta reale nelle diverse configurazioni DSP e nei diversi Program.
3. **Envelopes:** curve/tempi/valori di Attack, Decay, Sustain e Release e modalità Natural/Other.
4. **DSP e side-effects:** contesti degli algoritmi, eventuali cambi automatici a Clipping, pad, routing e timbro.
5. **Modulation:** mapping di LFO, Source1/2, FUN, depth e aftertouch secondo il contesto.
6. **FX/Spazio:** routing dei due blocchi FX e quantità/semantica realmente disponibili.
7. **Dinamica esecutiva:** velocity, aftertouch, registro e polifonia con Program PC1X reale.
8. **Installabilità:** formato patch/codec User Program e controllo delle risorse ROM realmente disponibili.
9. **Salvataggio/Rollback:** checksum+roundtrip e compatibilità OS1.01/OS2.02 separata.
10. **Test sonoro:** registrazione controllata della PC1X, ascolto comparativo e valutazione ripetibile.

## Quando generare una ricetta

È lecito produrre **una ricetta research_only** con scelta del Program factory più promettente e ipotesi di parametri, esplicitamente non installabile. Non è lecito produrre uno slider che cambia byte non verificati o dire "suona identico" senza una prova acustica. Una ricetta utilizzabile su PC1X, in modo affidabile, richiede dati sul modello, OS e sulle risorse del Program; i cambi MIDI verso lo strumento necessitano sempre consenso specifico.

## Sorgenti riutilizzate e seguiti

- [Schema v0.14](../schemas/pc1x-layer-field-atlas-v0.14.json) e [allowlist 0/56](android-edit-allowlist-evidence.md).
- [Esperimenti PC1X OS1.01 riportati](pc1x-next-os101-direct-observations.md); file originali non presenti qui.
- [Analisi architettura](sound-engine-research.md), [target app Android](android-tablet-target.md) e [funzioni esistenti](../android/docs/FEATURES.md).
- **Codex PC1X-033:** completare inventario reale per famiglia con accesso locale/GUI/fixture, senza contaminare i livelli di prova.
- **Codex PC1X-034:** esperimenti A/B offline PC2 Manager se disponibile; nessuna conclusione PC1X universale.
