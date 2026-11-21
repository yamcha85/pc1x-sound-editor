# PC1X-047 — gap analysis del catalogo parametri

Base: `schemas/pc1x-layer-field-atlas-v0.14.json` (56 campi candidati). Nessun dump o test hardware eseguito.

## Copertura indicizzata

Proof-card categorie: **9/9**; campi linkati senza duplicati: **56/56**; allowlist Android generale: **0/56**.

9/9 describes only the categories represented in the current 56-field proof-card index. It is not sound-engine completeness. Program-common, comprehensive FX, Setup, and undocumented DSP groups lack a complete candidate denominator.

| Gruppo | ID | Campi | Evidenza presente | Stato | Lacuna principale |
|---|---|---:|---|---|---|
| Amplification and amplitude envelope | `amplifier` | 22 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| DSP algorithm and clipping | `dsp` | 3 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| Envelope controls | `envelope` | 2 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| Pitch and filter | `filter` | 7 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Independent raw .syx inspection and same-baseline retest with OS/Program guard; output audio/keymap validation where claimed; all other values unknown |
| Keymap | `keymap` | 2 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Independent raw .syx inspection and same-baseline retest with OS/Program guard; output audio/keymap validation where claimed; all other values unknown |
| LFO | `lfo` | 10 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| Modulation and FUN | `modulation` | 7 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| Pitch | `pitch` | 2 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |
| Stereo mode | `stereo` | 1 | DEVICE_PC1X, EDITOR_PC2, STAT_PC2 | mixed; field-specific PC2 evidence; PC1X meanings are unverified except narrowly reported cases linked per field / 0 scrivibili | Per-file original PC1X byte values + program/OS identification + isolated readback/rollback + verified DSP/audio semantics |

## Verifiche read-only proposte

L'inventario machine-readable elenca 10 verifiche con condizioni, criteri di riuscita e stop gate. Sono piani, non risultati; questa attività non richiede prove hardware.

## Limiti e stato di editing

Gli ID e le descrizioni sono linkati alle fonti per evitare una seconda copia dei 56 record. Il dato isolato 453/474 è riportato come osservazione esterna per un solo Solar Lead User001 OS1.01, non riprodotta indipendentemente; la semantica generale e OS2.02 restano non verificati. Nessun dato PC2 abilita scritture PC1X.

## Validazione

Eseguito `python -m unittest tests.test_parameter_discovery_inventory tests.test_pc1x_parameter_registry -v`: 12 test passed. `python tools/build_parameter_gap_inventory.py` ha rigenerato l'inventario dal commit base corrente; `python tools/generate_android_parameter_catalog.py --check` ha riportato `Android catalog matches source`.
