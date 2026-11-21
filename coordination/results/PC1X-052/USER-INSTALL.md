# PC1X Next — build r3 con schermata Sound Test

Scarica l'APK dalla [release privata PC1X Next r3](https://github.com/yamcha85/kurzweil-pc1x-research/releases/tag/pc1x-next-v0.1.0-debug-r3-20261121). Serve l'accesso al repository GitHub.

Asset: `pc1x-next-v0.1.0-debug-r3-20261121.apk`  
SHA-256 atteso: `29C1C9A641FA4CA4F30147EFB01001EB15F2792587764494ED8FBEF95D0737C3`  
Dimensione: `9,761,199` byte  
Package: `it.giuseppe.pc1xcontrol` · versione Android `0.1.0` (versionCode `1`) · firma debug.

Prima di installare, confronta l'hash:

```powershell
Get-FileHash .\pc1x-next-v0.1.0-debug-r3-20261121.apk -Algorithm SHA256
```

Puoi aprire l'APK scaricato sul tablet oppure installarlo dal PC tramite ADB Wi-Fi già associato:

```powershell
adb devices -l
adb -s TABLET_IP:DEBUG_PORT install -r .\pc1x-next-v0.1.0-debug-r3-20261121.apk
adb -s TABLET_IP:DEBUG_PORT shell monkey -p it.giuseppe.pc1xcontrol 1
```

Sostituisci `TABLET_IP:DEBUG_PORT` con l'indirizzo mostrato in **Opzioni sviluppatore → Debug wireless**. La porta può cambiare; il tablet deve essere sulla stessa rete Wi-Fi del PC. Questa guida non dichiara verificata la conservazione dei dati locali durante l'aggiornamento: esporta prima eventuali dati a cui tieni.

## Cosa contiene la scheda SOUND TEST

In **Advanced → SOUND TEST** trovi Sound A (Solar Lead · User 001) e Sound B (Aurora Lead). Sono schede preparatorie: non contengono Program installabili e **TRY SOUND A/B è disabilitato**. Non viene inviato MIDI o SysEx e non avviene alcuna prova audio.

Il preflight resta bloccato perché mancano i payload Program verificati, il serializer PC1X e uno slot di destinazione confermato; l'allowlist di scrittura è `0/56`. Il comparatore file SysEx rimane nella diagnostica e non serve per la prova A/B. La release r2 è conservata come riferimento storico e non contiene questa schermata.
