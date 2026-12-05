# PC1X-135 — Collegamenti documentati

| Segnale | Pin o terminazioni | Verso o funzione documentata | Fonte |
| --- | --- | --- | --- |
| `/ASICS` | U1 CS8 → U9A G pin 1 | Abilitazione del decoder da CPU | PC1 f. 2 |
| CA15, CA16 | U9A A pin 2, B pin 3 | Indirizzo da CPU al decoder | PC1 f. 2 |
| `/MMABLECS` | U9A Y0 pin 4 → U8 | Selezione MABEL master | PC1 f. 2 |
| `/SMABLECS` | U9A Y1 pin 5 → U7 | Selezione MABEL slave | PC1 f. 2 |
| `/LISACS` | U9A Y2 pin 6 → U13 pin 20 | Selezione LISA | PC1 ff. 2–3 |
| Y3 | U9A pin 7 | Uscita senza connessione nello schema | PC1 f. 2 |
| CA, CD[15:0], R/W | U1 e dispositivi selezionati | Indirizzo e controllo da CPU, dati secondo il tipo di ciclo | PC1 ff. 2–3, NXP §3.5 |
| SMA, SMD, `/SMOE` | U7/U8, U21/U22/U24/U25, J7 | Indirizzo e abilitazione verso ROM, dati verso MABEL durante la lettura ROM | PC1 ff. 2 e 4 |
| KISI, KISO, `/TOPO` | U8 e U13 | Verso logico e protocollo aperti | PC1 ff. 2–3 |
| DACDATA, DACL_R, DACBCLK | U8 → U28 SDTI pin 3, LRCK pin 4, BICK pin 2 | Ingressi seriali dati e clock del DAC | PC1 ff. 2 e 5, AKM pp. 3 e 10 |

```mermaid
flowchart LR
    CPU["U1 MC68331"] -->|CS8, CA15, CA16| DEC["U9A 74VHC139"]
    DEC -->|Y0| M["U8 MABEL master"]
    DEC -->|Y1| S["U7 MABEL slave"]
    DEC -->|Y2| L["U13 LISA"]
    M ---|SMA, SMD, SMOE| ROM["PC2ROM e J7"]
    S ---|SMA, SMD, SMOE| ROM
    M ---|KISI, KISO, TOPO| L
    M -->|SDTI, LRCK, BICK| DAC["U28 AK4382"]
```

Le linee senza freccia rappresentano reti condivise. Il bus CPU accompagna le selezioni Y0–Y2.
