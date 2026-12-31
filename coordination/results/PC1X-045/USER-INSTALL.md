# Installare PC1X Next 0.1.0 debug

Scaricare `pc1x-next-v0.1.0-debug.apk` dalla [release privata](https://github.com/yamcha85/kurzweil-pc1x-research/releases/tag/pc1x-next-v0.1.0-debug-r2-20261121). L'account deve avere accesso al repository GitHub.

Verificare SHA-256 dell'APK prima di installarlo:

```powershell
Get-FileHash .\pc1x-next-v0.1.0-debug.apk -Algorithm SHA256
```

Valore atteso:

```text
B3074405A7B00BCFFAA560F20CE80EDE5A9ABE94D9EBFB2620C61D0B1BFC5F8C
```

Installazione/upgrade: aprire l'APK sul tablet e autorizzare temporaneamente l'installazione dalla sorgente scelta, se Android lo richiede. Il pacchetto è `it.giuseppe.pc1xcontrol`, versione `0.1.0`, firmato con chiave debug. Un upgrade con la stessa firma mantiene i dati app locali; la disinstallazione li elimina.

Per installare e avviare usando ADB Wi-Fi già associato:

```powershell
adb devices -l
adb -s TABLET_IP:DEBUG_PORT install -r .\pc1x-next-v0.1.0-debug.apk
adb -s TABLET_IP:DEBUG_PORT shell monkey -p it.giuseppe.pc1xcontrol 1
adb -s TABLET_IP:DEBUG_PORT logcat -s PC1X-MIDI
```

Al primo avvio offline aspettarsi `OFFLINE` e `No MIDI interface`; l'app non dovrebbe chiedere accesso USB/MIDI a freddo. Per questo collaudo non collegare l'interfaccia MIDI: il browser Program è una selezione locale e non cambia i suoni della tastiera. Le schermate parametri sono read-only. Questa build non abilita una scrittura di Program PC1X.
