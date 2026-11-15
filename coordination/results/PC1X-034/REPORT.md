# PC1X-034 — Esperimenti A/B PC2 Manager: bloccato

La dipendenza PC1X-033 è stata consegnata. L'eseguibile PC2 Manager 1.1 è presente localmente. Nell'ambiente desktop corrente `list_apps` mostra le finestre attive, ma il controllo computer restituisce `GetCursorPos failed: Accesso negato (0x80070005)` sia all'inizializzazione CUA sia tentando l'apertura del programma preesistente tramite sky. Non è possibile aprire e controllare la GUI, modificare valori, salvare/riaprire o verificare rollback e screenshot.

| Contesto | A/B, hash, diff, rollback |
|---|---|
| PC2 Manager 1.1, keymap/filtro/DSP/inviluppo/LFO/FX | Non eseguito; nessun valore, hash o effetto riferito come nuova osservazione. |

Sono disponibili rapporti storici citati dall'atlante, ma non sostituiscono gli esperimenti richiesti. Nessun MIDI/SysEx, modifica PC1X o file proprietario pubblicato. Serve una sessione Windows interattiva in cui il controllo desktop abbia accesso, quindi riaprire il task e svolgere gli A/B previsti. Nessuna deduzione `DEVICE_PC1X` dalle osservazioni PC2.
