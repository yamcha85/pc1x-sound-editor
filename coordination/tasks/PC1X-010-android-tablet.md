# PC1X-010 — Android TABLET: architettura, UX e specifica portabile

Priorità 1. Esecutore: PC1X Next. Task offline, senza comunicazione MIDI o modifiche alla PC1X.

## Obiettivo

La destinazione finale è un'app autonoma per TABLET ANDROID, touch-first, non Windows. Leggere prima docs/android-tablet-target.md e il viewer Python esistente.

## Attività

1. Specificare moduli separati: Program/layer model, codec/packing/checksum, field metadata con evidenze, persistence/backup, diff/undo, UI tablet e MIDI transport.
2. Valutare Kotlin + Jetpack Compose contro alternative ragionevoli, motivando stack e strumenti; predisporre layout landscape con browser Program e Layer più pannelli parametri touch e comportamento responsive in portrait.
3. Tradurre il parser di riferimento Python in una specifica neutrale, includendo formati osservati e campi non dimostrati. Proporre test vectors sintetici uguali tra Python e Android.
4. Progettare il primo prototipo ANDROID OFFLINE (senza MIDI) per aprire esempi sintetici e visualizzare nomi, raw, offset e livello di evidenza, senza generare Program da installare.
5. Proporre una successiva modalità Android MIDI in sola lettura via interfaccia USB-MIDI compatibile; descrivere quali verifiche servono per il modello effettivo di tablet e per distinguere comandi live da caricamento Program.
6. Pianificare fasi future di editing offline, backup/rollback e test reale con autorizzazione. Non assumere che PC1X OS2.02 abbia il formato OS1.01.
7. Se SDK Android presente, è ammesso solo un progetto Kotlin offline con UI di esempio, test e build dichiarati come realmente eseguiti; non includere dump o file proprietari.

## Deliverable

docs/android-tablet-implementation-plan.md; coordination/results/PC1X-010/REPORT.md e manifest.json. Eventuali sorgenti sotto android/ solo se verificabili. Specificare limiti e proporre successive attività per la vera app tablet. Non dichiarare un collegamento MIDI funzionante o APK validato senza prova.
