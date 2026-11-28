# Predizioni fissate prima del confronto fuori campione

Nel Classic E Piano, i tre layer privi dei tag 11 e 15 hanno per entrambi lo stesso payload espanso di sette byte, SHA-256 837885c8f8091aeaeb9ec3c3f85a6ff470a415e610b8ba3e49f9b33c9cf9d619. Le predizioni sono separate per tag, identiche come hash. Il controllo usando il default dell'altro tag è pertanto non discriminante.

Le coordinate espanse sono 30–37 per 11 e 54–61 per 15, incluso il tag. Per ogni assenza in Piano & Strings prediciamo il tag e il payload di hash fissato. Per ogni presenza richiediamo uguaglianza integrale alla sezione compatta, così che la presenza non venga confusa con una omissione. Il controllo Solar Lead usa le sezioni effettivamente presenti. I confini compatti derivano dallo scanner nativo e dai tag di layer, prima dell'ancoraggio DSP. Nessun adattamento dopo la lettura dell'holdout.
