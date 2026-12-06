# C-PC1X-070 — Audit indipendente del layout runtime LFO

Baseline 77225d38f6ee17d66ffe81bb757e7bee6db0c5d4. Fonti: [128](../../results/PC1X-128/summary.md), [129](../../results/PC1X-129/graph.md), [130](../../results/PC1X-130/REPORT.md), [131](../../results/PC1X-131/summary.md).

| Campo | Blocco compilato | Voce scratch (offset decimali, inclusivi) |
|---|---:|---|
| Puntatore Shape | +4 | 302–305 |
| Fase | +14 | 314–315 |
| Output iniziale | +16 | 316–317 |

Gli otto byte 306–313 non sono coperti dalle due copie osservate; non sono necessariamente inutilizzati. 131 descrive offset relativi alla cella del puntatore (non al cursore effettivo, nonostante l'intestazione della tabella). Se A3 entra a voce+306, le scritture previste a cella+12/+14 equivalgono a A3+8/+10; il prossimo fetch a cella+16 equivale ad A3+12, voce+318. Il fetch lungo leggerebbe 318–321; non è dimostrato che tali byte siano validi o inizializzati. Le letture ipotetiche a cella+4/+8/+10/+12 corrispondono a voce+306/+310/+312/+314. Shape 0 non scriverebbe fase/output secondo la decodifica statica. Non confondere tale predizione con una prova di esecuzione.

Controlli JS effettivamente eseguiti: relative_agreement, nonoverlap, byte_count, cursor_agreement, shift_controls, width_control, next_fetch (7/7 PASS), inclusi quattro spostamenti di cursore e larghezza errata. Sono controlli aritmetici su metadati, non una verifica indipendente delle istruzioni o della provenienza runtime. Per PC1X-132, richiedere identità della voce, fetch del puntatore 302–305, A3=voce+306 all'ingresso, scritture e prossimo fetch con writer noto; un indirizzo coincidente non basta. Nessuna modifica a codec, allowlist o firmware. Gate Python non eseguito: connettore remoto, repository locale non disponibile. Nessun test Android, MIDI o hardware.
