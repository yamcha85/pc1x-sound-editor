# PC1X-145 — Verifica dell’ispettore Android v2

Baseline `d1a8c284e136bc3d19b1c5a61f78839946b29f87`. Riutilizzare la vista, il selettore SAF e il decoder v1. Il percorso v2 resta in sola lettura.

- I sette rapporti locali del 144 occupano fra 71.309 e 252.591 byte. Il limite v2 è 384 KiB, con circa il 56% di margine sul rapporto misurato più grande. Il limite v1 resta 64 KiB. Verificare entrambi i confini, la lettura SAF limitata e la conservazione del rapporto dopo rifiuto o annullamento.
- Verificare su fixture sintetiche i 18 ID, le due word BE16, i byte, il contesto, le classi di evidenza, i duplicati e i diff ricostruiti. Provare dal percorso esistente il cambio Program e layer, il filtro e la separazione fra raw, riferimenti modellati e PC2.
- Su un emulatore isolato, aprire dal selettore Android il profilo factory v2 e i due A/B v2 OS 1.01, quindi un rapporto v1. L’A/B keymap deve mostrare `0x00AE → 0x00B1` e l’A/B filtro `0xF4 → 0x00`, una riga diversa per confronto. I riferimenti modellati OS 2.02 devono comparire nel relativo profilo factory. I rapporti reali e gli screenshot rimangono locali.
