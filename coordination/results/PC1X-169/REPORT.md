# PC1X-169 — Modello numerico offline delimitato LFO e FUN

**Esito: accepted in self-review, non indipendente.** Aggiunto un tool numerico read-only e riusato dall’inspector; modello matematico, compile evidence e runtime sono separati.

## Base e risultato

- Base del task: commit PC1X-168 verificato `5abeb4ff0c4e62857e0af2e4f7bdbb861316d290`; claim `f6b924e`; sorgente testata `6f35819328c2fadfef3994396fcf4f8d5ab651fe`.
- Branch: `codex/pc1x-169-modulation-reference-main`; implementazione locale esistente riusata senza duplicarla.
- `tools/modulation_reference.py` fornisce funzioni pure e CLI JSON. LFO Shape 20/21 applica la trasformazione documentata a una word unsigned 16-bit. FUN modella signed ADD/SUB e i limiti statici di overflow `0x8001`/`0x7FFF`.
- La compilazione LFO è marcata osservata soltanto per i casi PC1X-128 dichiarati; runtime, frequenza e resa sonora restano `UNKNOWN`. FUN è associato strutturalmente solo a Solar Lead, layer 1, OS 2.02 e codici 1/2; istanza compilata, provenienza/scaling degli operandi e runtime restano `UNKNOWN`.
- `tools/inspect_sound.py` riusa il modello LFO comune; contesti non provati non sono promossi. Nessuna semantica o editabilità è aggiunta.

L’enumerazione esaustiva delle 65.536 word nei test conferma proprietà matematiche: Shape 20 produce 65.536 uscite distinte; Shape 21 produce 8.192 valori da 0 a 8.191, ciascuno con molteplicità 8. Ciò non dimostra raggiungibilità o runtime PC1X.

## Esempi CLI ripetuti

- LFO Solar Lead, formato `pinned_pc1_os202_primary_compact`, OS 2.02, layer 1, phase `0x4000`, Shape 20: modello `0x7FFF`, compilazione `observed_context_match`, runtime `UNKNOWN`.
- FUN Solar Lead, stesso contesto, ADD con parole `0x7FFF` e `0x0001`: il modello statico restituisce `0x7FFF` con overflow/saturazione; compilazione e runtime `UNKNOWN`.
- Entrambi i risultati dichiarano `editing_authorized: false`.

## Verifiche e limiti

- `python -m unittest tests.test_modulation_reference -q`: **7/7 PASS**, inclusi vettori archiviati, enumerazione LFO completa, signedness/overflow FUN, contesti sconosciuti e CLI JSON.
- Regressione `python -m unittest tests.test_inspect_sound -q`: **12/12 PASS**.
- Gate `python tools/run_task_checks.py --base 5abeb4f`: **PASS 12/12**, scope `full`, `dirty=false`, su `6f35819328c2fadfef3994396fcf4f8d5ab651fe`. Python: **535 test, 2 skip**. Android: PASS con SDK locale selezionato tramite `ANDROID_HOME` e `ANDROID_SDK_ROOT` solo per il processo.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-3in09wjz`. Nessun emulatore/dispositivo, test strumentale, CI, hardware, audio, MIDI/SysEx o prova fisica.
- Nessuna promozione allowlist o capability di scrittura. Self-review, non indipendente; PR/remoto non verificati e branch non pubblicato.
