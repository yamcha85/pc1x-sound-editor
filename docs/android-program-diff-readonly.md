# PC1X-021 — confronto offline read-only di due Program

La sorgente Android canonica `android/` ora include il modello `ResearchProgramDiff`: confronta due copie SysEx del **medesimo Program** senza trasmettere MIDI o creare file. Non è ancora collegato a una schermata touch.

Il comparatore riusa `ResearchProgramCodec.parseObservedFrame()` per validare la forma SysEx **osservata** (frame, checksum, nome, dimensione, padding) e ottenere un corpo decoded nuovo. I frame devono avere **header/metadata identici byte per byte** e uguali dimensioni del corpo; altrimenti il confronto viene rifiutato. La differenza viene misurata su **tutti i byte** del corpo (522/754/986/1218), incluso il prefisso comune di 290 byte.

Ogni delta contiene offset zero-based nel corpo, valore raw prima/dopo e, solo oltre offset 290, numero di layer e posizione relativa al record candidato da 232 byte. Sono prodotti SHA-256 di entrambe le copie. Il risultato è un oggetto in memoria che contiene soltanto metadati/differenze, non copie di SysEx. Nessuna conversione automatica in parametri sonori: un raw modificato al relativo +227, ad esempio, **non** identifica una funzione Clipping verificata sulla PC1X.

Test Kotlin sintetici coprono 1–4 layer senza differenze, 4 cambi nel corpo con offset/strati corretti, header differente, corpo differente, checksum invalido, hash e immutabilità. Non usano file PC1X reali, non provano l'OS 2.02 né gli effetti sul suono.

**Non incluso:** picker Android di due file, UI comparazione, export, MIDI, modifica Program o installazione. PC1X-018 rimane blocked.
