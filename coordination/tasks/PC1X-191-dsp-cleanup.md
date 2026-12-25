# PC1X-191 — Pulizia calcolo consultivo DSP

Owner PC1X Next, P1. Base `cc11a5f5ffa0ac4803df31ed78bd5b4e912a0f47`; dipendenze PC1X-190 accepted e C-PC1X-096 done. I due strumenti riusano i margini ma duplicano calcolo degli intervalli congiunti e classificazione; unificare le sole funzioni pure senza cambiare interfacce JSON, contesti, messaggi, controlli o replay. Nessuna modifica ad allowlist, codec o hardware.

Test esistenti dei due strumenti e planner, inclusi 203 confronti e replay del corpus locale hash-pinned; verificare contratti invariati, input invalidi e provenienza. Un incremento, massimo due correzioni, stop su regressione o dati mancanti. Gate `python tools/run_task_checks.py --base cc11a5f5ffa0ac4803df31ed78bd5b4e912a0f47`; report, manifest e self-review esplicita, senza provare su dispositivo o promuovere capacità.
