# C-PC1X-027 — ricerca parametrica read-only

La ricerca opera soltanto sulle righe già selezionate dal contesto corrente, mantenendo ordine, ID e capability. Non raggruppa per nome o CC. Ricerca case-insensitive AND per token su ID, etichetta e categoria; stringa vuota mostra tutte le righe del contesto; input non stringa restituisce zero risultati. Non è una validazione di patch né un'autorizzazione di scrittura.

12 asserzioni JS eseguite su tre righe sintetiche (due etichette identiche con ID distinti); identità, ordine, query vuota, filtro multiplo, input invalido e nessuna promozione verificati. Nessuna integrazione Android, prova hardware o modifica allowlist. Il filtro è un riferimento, non un requisito di API Kotlin.

```js
const filter = (rows,query)=>{if(typeof query!=="string")return [];const terms=query.trim().toLowerCase().split(/\s+/).filter(Boolean);return rows.filter(row=>{const hay=[row.id,row.label,row.category].filter(x=>typeof x==="string").join(" ").toLowerCase();return terms.every(t=>hay.includes(t))})};
const rows = [
  {
    "id": "generic:cc1",
    "label": "Mod Wheel",
    "category": "controller",
    "editable": false
  },
  {
    "id": "factory:0:001:cc1",
    "label": "Mod Wheel",
    "category": "controller",
    "editable": false
  },
  {
    "id": "dsp:1",
    "label": "Low Pass",
    "category": "filter",
    "editable": false
  }
];
```
