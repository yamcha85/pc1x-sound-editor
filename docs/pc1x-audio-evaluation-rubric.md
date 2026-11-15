# PC1X Sound Creator — protocollo di valutazione sonora (C-PC1X-004)

**Data 15/11/2026 · Protocollo, NON misura audio già effettuata.**

L'obiettivo è capire se un Program realmente riprodotto sulla **PC1X fisica** si avvicini a una descrizione o a un riferimento musicale legittimo. Nessun artista è un target fisso; una valutazione «97% fedele» è vietata finché non è stata definita e misurata con rigore.

## Condizioni minime per un test ripetibile

- Identificare modello esatto PC1X, firmware/OS conosciuto, programma sorgente/slot, impostazioni FX, controller, velocity, dinamica/aftertouch, Local Control, eventuali zone e percorso audio della tastiera.
- Usare una sequenza di note e registri nota, e più velocità (piano, medio, forte) laddove possibile; includere note tenute, staccato e release. Consentire misure simili per riferimento e risultato; non scambiare differenze di volume con differenze timbriche.
- Registrare, con consenso, l'uscita della PC1X con interfaccia audio, sample rate e gain dichiarati. Conservare audio eventualmente protetto **solo localmente**, con hash/metadati consentiti nel repo. Non registrare né inviare MIDI senza permesso specifico.
- Annotare se la sorgente di riferimento è **solo descrizione testuale**, audio realmente analizzato, performance commerciale non confrontabile direttamente, o registrazione della PC1X reale. Una descrizione non permette confronto numerico spettrale.

## Dimensioni di valutazione

| Dimensione | Che cosa ascoltare/misurare | Possibile osservazione | Limite |
|---|---|---|---|
| Attacco/transiente | latenza percepita, salita envelope, percussività | tempi in ms se tracce confrontabili | riconoscimento nota e gain coerenti |
| Sustain/decay/release | tenuta, decadimento, coda dopo Note Off | curve RMS ed envelope; giudizio umano | il riverbero confonde il release |
| Brillantezza/spettro | distribuzione armoniche, presenza, nasale/dolce | spettro medio, centroid, bande d'energia | timbro dipende da pitch e velocity |
| Saturazione/grana | shaper/distorsione, rumore e armoniche | rapporti armonici, THD apparente, ascolto | non confondere saturazione digitale/clipping input |
| Movimento/modulazione | vibrato, LFO/tremolo, variazioni del filtro | frequenza/profondità apparente in registrazione | misure richiedono nota stabile |
| Spazio/effetti | quantità delay/reverb, stereo e transiente wet/dry | decay, ampiezza stereo, ascolto | dipende da registrazione e mix |
| Articolazione/controllabilità | aftertouch, wheel, CC, risposta ai registri | test esecutivo ripetuto; giudizio motivato | non dedurre supporto da GUI PC2 |
| Suonabilità/live | polifonia, latenza, uniformità tastiera, combinazione con altri suoni | test live su più tasti/zone | serve dispositivo fisico autorizzato |

## Livelli di prova e rubric qualitativa

**Nessuna misura presente:** `not_tested`. **Ricetta documentata ma non suonata:** `research_only`. **Ascoltato su PC1X, non confrontabile:** `device_audition`. **Confronto locale controllato:** `controlled_comparison`.

Solo in un confronto effettivo, si possono assegnare per ogni dimensione voti **ordinali 0–4**: 0 molto differente, 1 differenze forti, 2 parzialmente simile, 3 vicino, 4 sostanzialmente vicino per il criterio specifico. **Non sommare automaticamente i voti in una percentuale di somiglianza generale**; accompagnare ogni voto con note, confidence e provenienza. Se il riferimento è solo testo, riportare `not_comparable` per le misure audio e valutazione descrittiva esplicita.

## Ciclo di miglioramento

1. Definire target timbrico e criteri importanti (ad esempio espressività per un lead oppure release/spazio per un pad).
2. Stabilire il Program factory PC1X più vicino e una ricetta attuale, con solo controlli esistenti/permessi.
3. Verificare che ogni parametro da cambiare sia mappato e che la variazione non superi le guardie; nessuna modifica SysEx non convalidata.
4. Eseguire **solo dopo autorizzazione** una prova audio su PC1X con scenario fisso.
5. Annotare problemi percepibili, alterare un fattore alla volta in ambiente consentito, registrare la nuova variante, confrontare.
6. Concludere con recipe/Program, evidenza, motivazione e limitazioni, anche quando l'obiettivo è **irrealizzabile** con risorse PC1X.

## Report minimale consigliato

Metadati: task/target ID, source/provenienza, Program OS/ROM, esecutore e data, ambiente audio, nota/velocity, effetti e controller, file locale/solo hash, dimensioni valutate con voti o `not_comparable`, note e confidenza, stato di installabilità/rollback. Mai includere audio commerciale protetto in GitHub.

Questo documento consente di progettare i test; **non** attesta che siano stati eseguiti. L'implementazione di un eventuale tool di confronto automatico richiede altre prove e Codex/audio locale.
