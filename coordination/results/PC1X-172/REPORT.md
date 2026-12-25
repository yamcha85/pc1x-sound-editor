# PC1X-172 — Integrazione dell'ispezione raw Envelope v3

**Esito: accepted in self-review, non indipendente.** Portata sulla base locale aggiornata l'ispezione read-only dei 17 candidati AmpEnv/Env Control, mantenendo le modifiche PC1X-169 e i report v1/v2.

## Provenienza e integrazione

- Task start `9cc35b7f67a411191de5d5c1aff165d56742ada8`; claim `4e9ae24`; preregistrazione `fe95b85`; sorgente integrata/testata `82fc01c4249185fc01657664b555cbef05ad0219`.
- Consegna sorgente: `origin/codex/pc1x-166` (head `77a840af3f92b84c1c01bc40f730aca560529412`), testata a `23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6`, base comune storica `65ff873`. Il ramo remoto non è stato modificato.
- Hash/dimensioni degli 11 artefatti Git sorgente verificati **11/11**; tre input local-only PC1X-153/063/064 verificati **3/3**. Il verificatore sorgente è stato eseguito in un worktree temporaneo pulito e poi rimosso: **128/128** record Primary identici fra le immagini pinned, **416** layer OS 1.01, tag 0x20/0x21 unici e bounded in **416/416** layer, **17/17** coordinate coperte. Output aggregato soltanto; nessun firmware, dump o valore raw è stato emesso o aggiunto a Git.
- Portati selettivamente i delta applicativi dei commit sorgente `63e9bf9`, `e83d575` e `23ac19e`. Escluse le modifiche estranee a governance, code, raccomandazioni e task precedenti. `tools/inspect_sound.py` conserva il modello condiviso LFO/FUN di PC1X-169.

## Risultato

- `tools/inspect_sound.py --extended` genera report v3 con **35 campi per layer**: 18 campi precedenti e 17 candidati Envelope byte-width. Schema, bounds compatti/Form 1, allineamento con l'atlante e riferimenti sono verificati.
- Il decoder Android supporta v1/v2/v3; la UI esistente presenta i 17 campi raw nel gruppo Envelope, in sola lettura. Motivazioni comparative e classe d'evidenza restano canoniche e vincolate al campo; testi non attendibili o contesti incoerenti vengono rifiutati.
- Ogni campo aggiunto conserva semantica, unità, dominio e scrivibilità `UNKNOWN`; `editing_authorized=false`. Nessuna modifica ad allowlist, catalogo dei 56 ID, serializer, export o MIDI/TX.

## Verifiche

- Audit aggregato sorgente: PASS, come sopra; input privati non pubblicati.
- `python -m unittest tests.test_inspect_sound tests.test_modulation_reference -q`: **21/21 PASS**, inclusa regressione PC1X-169.
- `:app:testDebugUnitTest --tests it.giuseppe.pc1xcontrol.pc1x.SoundInspectionDecoderTest`: **23/23 PASS**. Il primo tentativo non configurava l'SDK; il retry con `ANDROID_HOME` e `ANDROID_SDK_ROOT` impostati solo per il processo è riuscito.
- `python tools/run_task_checks.py --base 9cc35b7`: **PASS 12/12** sul commit pulito `82fc01c4249185fc01657664b555cbef05ad0219`, scope `full`; Python **543 test, 2 skip**; Android PASS.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-a9z3w1r2`.
- Compose/SAF non eseguiti su emulatore: il gate compila il test APK ma non lo esegue. Nessun dispositivo, tablet, CI, MIDI, audio o hardware.

La consegna sorgente aveva un follow-up indipendente `APPROVE` circoscritto alla correzione P3 dello schema. Questo port e la presente review sono una self-review, non una review indipendente completa. Branch locale non pubblicato; PR non verificata.
