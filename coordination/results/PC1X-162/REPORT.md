# PC1X-162 — Selezione FX-A e mix

**GO strutturale circoscritto ai tre ID dichiarati nel Program osservato.** Nei frame Solar Lead User 001, la word big-endian a offset corpo 44–45 assume 200, 102 e 335 quando il resoconto della sessione indica rispettivamente Basic Chorus Delay, 4-Tap Delay e Synth Distortion. I tre frame hanno checksum, packing e roundtrip verificati dal 152. La prova riguarda associazione osservata fra pannello riferito e word, con cambi multipli nel corpo.

| Caso | Word 44–45 | Altre differenze rispetto a FX-A 200 |
|---|---:|---|
| 4-Tap Delay | 102 | 42, 43, 56, 57, 58, 59 |
| Synth Distortion | 335 | 43, 56, 57, 58, 59 |
| Ritorno iniziale FX-A 200 | 200 | 56 e 58 ancora diversi |
| Ritorno finale FX-A 200 | 200 | frame integralmente identico alla baseline |

Il numero 335 supera il dominio di un byte. La word inversa e la coppia adiacente 43–44 non coincidono con i tre ID. Il controllo FX-B cambia il suo byte 49 per gli effetti 17 e 21 mantenendo la word FX-A a 200. La documentazione PC1 identifica 102 e 335 con le etichette riportate; questi controlli distinguono i candidati osservati, senza escludere un'ulteriore rappresentazione altrove. Le differenze di 56/58 sono co-variazioni, non prova del loro caricamento automatico come default.

Il primo ripristino non è identico: 56 passa da 50 a 100 e 58 da 38 a 30. Il ritorno successivo con mix corretti è identico. Nessun riservato indipendente è disponibile. La serie è unica e l'OS 1.01 è riferito, non attestato dai frame. Non si dimostrano semantica audio, dominio generale, scrivibilità o effetto degli altri byte.

Il catalogo read-only 159 include i tre soli ID della word big-endian in un contesto FX-A di selezione e segnala la dipendenza osservata. Il decoder lascia un valore non osservato o un contesto incompleto in stato non verificato, senza autorizzare editing. Il confronto integrale, con tutti gli offset frame, SHA e ritorni, rimane nel file locale del 152.
