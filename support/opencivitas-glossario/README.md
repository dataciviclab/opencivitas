# opencivitas-glossario

**Dizionario degli indicatori, determinanti e codici OpenCivitas.**

Unisce i 3 fogli dei file XLSX di metadati dal portale Liferay (`{year}_Metadati_Ind_FC{code}_{sigla}_{n}`, URL con UUID):

| Tipo | Foglio | Descrizione | Righe/anno |
|---|---|---|---|
| IND | Indicatori | Nome, descrizione, tipo, funzione degli indicatori di performance | ~350 |
| DET | Determinanti | Fattori di contesto (F_*) con descrizione | ~130 |
| COD | Codici | Decodifica codici anomalia (es. COD_SPS_QUEST) | ~130 |

## Pipeline

```
preprocess.py {year} raw_input.csv
  → scarica 7 XLSX, estrae 3 fogli ciascuno, unisce in CSV

clean.sql → pass-through (normalizza)

mart.sql → pass-through (select * from clean_input)
```

## Anni

2017, 2018, 2019, 2021, 2022, 2023 — ogni anno produce il suo mart.
(2020 assente: solo FSC, nessun indicatore pubblicato. 2015-2016 fuori copertura: il portale parte dal 2017.)
Dal 23/12/2026 è incluso anche il metadato `2018_Metadati_Ind_FC50TOT_1.xlsx` per l'ambito `servizi_totali` 2018.
Il candidate principale referenzia il mart con `{root}/data/mart/opencivitas_glossario/{year}/mart_metadati.parquet`.
