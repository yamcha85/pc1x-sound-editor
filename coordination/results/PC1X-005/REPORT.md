# PC1X-005 — Amplification Pad 0 / 6 / 12 dB

Prova EDITOR_PC2: PC2 Manager 1.1 in Wine, contenitore con rete `none`, MIDI simulato; Solar Lead layer 1, Single Layer Edit, Natural ON, algoritmo 1. Nessuna prova hardware PC1X né modifica diretta dei byte. I `.pc2` sono locali, gli screenshot sono pubblicati.

A1 normalizzato e riaperto mostra [Amplification Pad 0 dB](A1-amp.png). Il campione creato nella precedente prova isolata `0 → 6 dB` è stato ora chiuso e riaperto: mostra [Pad 6 dB](pad6-reopen.png). Il successivo cambiamento solo di Pad a `12 dB` è stato salvato, chiuso e riaperto: [Pad 12 dB](pad12-reopen.png). Riportando Pad a `0 dB`, il file `ret` salvato e riaperto [mostra 0 dB](return-reopen.png) ed è **identico ad A1** sull'intero file.

Tutti i file hanno 82752 byte. Confronti completi, offset zero-based: il corpo Solar Lead inizia nel file a 50374, il primo layer al relativo 194.

| Confronto | Offset file | Corpo PC2 | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| A1 → Pad 6 dB | 50794 | 420 | 226 | `00 → 01` |
| A1 → Pad 12 dB | 50794 | 420 | 226 | `00 → 02` |
| Pad 6 → 12 dB | 50794 | 420 | 226 | `01 → 02` |
| Pad 12 dB → ritorno 0 dB | 50794 | 420 | 226 | `02 → 00` |
| A1 → ritorno | — | — | — | nessuna differenza |

Il byte relativo **227 rimane `05` in tutti i campioni**; questo esperimento non identifica il significato del bit `04`. I tre valori `00 / 01 / 02` sono associati a `0 / 6 / 12 dB` solo nei campioni PC2 dell'editor, senza affermare una formula universale o un comportamento PC1X.

SHA-256: A1/ritorno `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d`; 6 dB `795f19f5daabd943155fe046567379ec195a96606f067d3a1e386d04d556e45c`; 12 dB `ff2df2a732fcdf2acc14a758c4c469218a9ab14cf5c161fc6290a4d926c055ff`. Il [manifest](manifest.json) include percorsi locali, hash, screenshot e differenze complete. Senza i `.pc2` locali il revisore non può ricalcolare autonomamente i diff dei file.
