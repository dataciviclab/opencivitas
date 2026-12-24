# Notes

## Tecnico

- il file sorgente è un XLSX diretto dal portale Liferay (`Metadati_Enti_FSC_2025.xlsx`, sheet `anagrafica_enti2025`); il vecchio ZIP su `docs.opencivitas.it` è dismesso
- colonne viste nel probe:
  - `USERNAME`
  - `DENOMINAZIONE`
  - `PROVINCIA`
  - `REGIONE_DES`
  - `REGIONE_ISTAT_COD`
- `support.comuni_master` (external, `dataset-incubator`, layer clean, anno 2026) arricchisce il clean/mart con `codice_istat`, `codice_catastale`, `sigla_provincia`, `join_comuni_master_ok`, `match_comuni_master`

## Analitico

- questo dataset non è un candidate di filone, ma un support dataset
- serve a rendere leggibili i candidate FSC che nascono dal file long variabile-valore
- copertura 2025 con comuni_master: 6.554/6.557 comuni (`CASTEGNERO`, `LIRIO`, `NANTO` restano fuori: fusioni/varianti non presenti nello snapshot 2026)
- gli aggregati `ZZ999*` non hanno codice ISTAT: restano con `join_comuni_master_ok = false`
- `mart_enti` espone `livello_ente` (`comune`, `regione`, `nazionale`, `altro`) derivato da `username`, per filtrare gli aggregati senza stringhe `LIKE` nel consumer

## Cautele

- il perimetro dell'anagrafica è annuale `2025`
- l'anagrafica 2026 della fonte contiene 6.572 righe (6.556 comuni) e omette Roma (`RM091SIF11US`): usarla come unico snapshot farebbe perdere la geografia di Roma in tutti gli anni storici
- `codice_istat` è nullable e con flag: non usarlo come chiave obbligatoria dei mart né per join ISTAT senza gestire i NULL
- l'estensione ad altri anni dell'anagrafica FSC va verificata separatamente
