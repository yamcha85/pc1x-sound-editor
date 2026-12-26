# PC1X-192 — Reverb Time nell’ispettore FX

L’ispettore Android presenta il codice 16 come 2.2 s, riferimento firmware OS 1.01 C-PC1X-109. La vista mantiene il valore raw e la distinzione dal catalogo PC1X-159. Richiede il nome Solar Lead nel frame, selettore candidato 18 e contesto dichiarato User 001, Sax Chamber, OS 1.01. Lo slot e l’OS restano dichiarati dal catalogo. Il campo è in sola lettura.

Su 2827e3a il gate completo ha superato 12/12 controlli, Python 581 test con 2 skip, Android testDebugUnitTest, assembleDebug e assembleDebugAndroidTest. ExperimentalFxInspectorTest 10/10, inclusi contesti discordanti, codici vicini e frame alterato. Log locale pc1x-checks-br0p1dhx.

Replica offline con le classi Kotlin compilate e il catalogo Android sulla terna C-PC1X-095, hash PC1X-152 verificati prima e dopo. In ordine baseline, readback e ripristino, l’ispettore restituisce 14 → 1.9 s dal catalogo, 16 → 2.2 s dal firmware e 14 → 1.9 s dal catalogo. Il ripristino è identico al primo frame. Nessuna installazione, esecuzione su dispositivo o prova hardware.
