# Verifica dei trace Note On già acquisiti oltre PC1X-121

Nelle nove esecuzioni ordinarie comuni a PC1X-120 e 121, il prefisso degli eventi registrati nelle 40 istruzioni di 121 coincide esattamente con il corrispondente prefisso di 120. Dopo quel prefisso, la traccia 120 contiene ancora **11 eventi di memoria** nel testimone anchor e **7 eventi** in ciascuno degli altri due, per ciascuna variante. Nessuno si sovrappone alle celle voce candidate livello e tempo Release1. Il conteggio è di eventi di memoria, non di istruzioni.

La verifica usa trace già acquisiti, non prolunga il replay e non dimostra l'assenza di un consumer dopo il punto d'arresto precedente, durante Note Off o in un altro percorso. L'assenza riguarda unicamente le nove esecuzioni e le due celle fissate. I controlli sintetici di 120 e 121 hanno destinazioni diverse e non sono trattati come repliche indipendenti.

L'audit locale `%LOCALAPPDATA%/Pc1xResearch/PC1X-archived-voice/audit.py` verifica gli hash dei trace, il prefisso e la sovrapposizione per larghezza. Nessun firmware o trace grezzo è pubblicato. Il prossimo passo richiede una radice o continuazione runtime ancorata oltre il punto d'arresto di 120: ripetere queste stesse tracce non può trovare il consumer.

[Preregistrazione](pc1x-voice-archived-trace-preregistration.md) · [PC1X-120](../coordination/results/PC1X-120/REPORT.md) · [PC1X-121 PR](https://github.com/yamcha85/kurzweil-pc1x-research/pull/58)
