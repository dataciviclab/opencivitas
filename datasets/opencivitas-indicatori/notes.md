# opencivitas-indicatori — Note

## Origine

Fonte: [OpenCivitas](https://www.opencivitas.it/portale/open-data) (ANCI/Sogei).
CSV in formato EAV (USERNAME;Indicatore;Valore;Anomalia;Privacy), scaricati
direttamente dal portale Liferay (URL con UUID). Il vecchio `docs.opencivitas.it`
è dismesso.

## Due ere

- **2009-2013**: formato wide (spesa storica, fabbisogni), chiave = COMUNE_CAT_COD
- **2017-2022**: formato EAV (indicatori e determinanti), chiave = USERNAME
- **2023**: naming nuovo sul portale Liferay (sigle estese `AMMINISTR`/`TERR_VIAB`,
  suffisso `_01_IT`) — gestito nel preprocess via la mappa `PORTAL`; schema CSV
  identico agli anni precedenti

Questo candidate copre la **seconda era**: 7 ambiti × 6 anni (2017-2023, salto 2020) in formato EAV.
(2015-2016 fuori copertura: il portale parte dal 2017.)

## Pipeline

```
preprocess.py {year} raw_input.csv
  → scarica i 7 CSV ambito dal portale, unisce con colonna ambito
  
clean.sql
  → normalizza username, anno, indicatore
  → converte valore (decimale , → .)
  → LEFT JOIN enti su username (denominazione, provincia, regione)
  → LEFT JOIN glossario su (codice_indicatore, anno, ambito)
  
mart_comuni
  → pivot comuni × anno, geografia da anagrafica 2025, benchmark e fasce popolazione
  → include join_enti_ok (false per comuni non presenti nell'anagrafica 2025)
  → nessun codice_istat: al momento non esiste un master comunale ISTAT nel repo

mart_indicatori
  → statistiche per anno × ambito × indicatore sui soli comuni
  → filtro livello_territoriale = 'comune' (niente regioni/ITALIA/aree)

mart_indicatori_core_serie
  → serie annuale dei tre indicatori core del brief 2023 (raccolta differenziata,
    spazi scolastici, servizi sociali), solo comuni con join_enti_ok
  → n_comuni, copertura_pct, media, mediana

mart_indicatori_core_regioni
  → sintesi regionale dei tre indicatori core, stesso perimetro join_enti_ok
  → n_comuni, copertura_pct, media, mediana
```

## Support dataset

| Nome | Ruolo | Note |
|---|---|---|
| `opencivitas_fsc_enti_rso` | Anagrafica enti 2025 | username → denominazione/provincia/regione; include 16 righe aggregate `ZZ999` |
| `opencivitas_glossario` | Dizionario | 3 fogli per anno: IND + DET + COD; dal 23/12/2026 include anche il metadato 2018 `servizi_totali` |

## Qualità

- Drop 9-14%: valori testuali/vuoti attesi nella fonte
- Enti con geografia: 6.511 nel 2017, 6.557 nel 2023 (`join_enti_ok=false` per i comuni non presenti nell'anagrafica 2025)
- Glossario coperto: ~100% (il metadato 2018 `servizi_totali` è stato recuperato dal portale; `join_metadati_ok=false` 2018 → 0 dopo il rebuild)
- Duplicati: 0 (sulla chiave username+anno+ambito+indicatore)
- Righe aggregate (regioni/ITALIA) presenti nella fonte: marchiate nel clean con
  `livello_territoriale`; `mart_comuni` e i mart Explorer usano solo `comune`
- `mart_comuni` conserva anche i comuni non agganciati all'anagrafica 2025:
  chi legge il mart deve filtrare `join_enti_ok = true` se serve la geografia
- Niente `codice_istat` comunale: le mappe comunali e i join ISTAT restano fuori perimetro

## Placeholder toolkit

- `{root}` → output root (es. `.../dataset-incubator/out`)
- `{year}` → anno corrente del candidate
- `{support.*.mart}` → mart del support dataset
