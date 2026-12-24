# opencivitas-glossario — Note

## Origine

File XLSX di metadati dal portale Liferay OpenCivitas (URL con UUID, es. `{year}_Metadati_Ind_FC{code}_{sigla}_{n}`).
Ogni file contiene 3 fogli: Indicatori, Determinanti, Codici.

## Pipeline

```
preprocess.py {year} raw_input.csv
  → download 7 XLSX (uno per ambito)
  → estrae 3 fogli da ciascuno
  → unisce in CSV unico con colonne: codice_indicatore, descrizione, tipo, categoria, funzione, ordine, anno, ambito

clean.sql → pass-through (normalizza trim/cast)

mart.sql → pass-through + curatela unita/definizione/direzione per i 15 indicatori
  esposti in mart_comuni (altri codici: NULL). La fonte XLSX non ha colonne
  strutturate per questi campi.

Backfill descrizioni 2023: 49 coppie codice+ambito recuperate dall'anno
precedente con descrizione univoca (`descrizione_stato='recuperata'`,
`descrizione_anno_fonte`); 3 conflittuali (finestra temporale che cambia) e
4 senza anni precedenti restano NULL con `descrizione_stato='mancante'`.
```

## Anni

6 anni: 2017, 2018, 2019, 2021, 2022, 2023.
(2020 assente: nessun indicatore pubblicato. 2015-2016 usciti dalla copertura:
il portale nuovo parte dal 2017.)

## Note

- Fonte unica: portale Liferay OpenCivitas, XLSX diretti con URL a UUID
  (il vecchio dominio `docs.opencivitas.it` è dismesso).
- Mappa esplicita `PORTAL` anno → {ambito: "nome/uuid"} nel preprocess: i
  suffissi variano tra anni (es. TOT 2019 `_2`, TOT 2022 `_1`) e non sono
  ricostruibili da una regola unica.
- **2018 TOT**: il 23/12/2026 è stato verificato che il portale pubblica ora il
  metadato `2018_Metadati_Ind_FC50TOT_1.xlsx` (prima assente o non linkato).
  È stato aggiunto a `PORTAL[2018]["TOT"]`; copre gli 87 codici e le 573.728
  righe `servizi_totali` 2018 che prima restavano senza descrizione. Per gli
  anni precedenti il file può essere cambiato nel tempo: verificare l'inventario
  SO (`catalog_inventory`) prima di aggiornare gli UUID.
- 2023: XLSX dal portale con naming nuovo e sigle estese; **fogli e colonne
  diversi** dal 2022:
  - fogli `Indicatori_FC90_*` / `Det_FC90_*` (prefisso abbreviato) / `Codici_FC90_*`
  - colonne italiane (`Codice Indicatore`, `Descrizione`, `Tipo di indicatore`,
    `Funzione`, `Var Ord`) — il preprocess le mappa via `_pick` accanto al
    vecchio schema `VAR_IND_*`
- 2023 descrizioni mancanti: 38 codici (56 righe) hanno `Descrizione` vuota nella
  fonte. Le righe restano nel glossario con `descrizione` NULL (non più `'nan'`),
  così `codice_indicatore`/`tipo` continuano a essere agganciabili; la validazione
  clean non richiede più `descrizione` non nulla.
- I determinanti (DET) e i codici (COD) variano per anno
- Il candidate referenzia il mart via `{root}/data/mart/opencivitas_glossario/{year}/mart_metadati.parquet`
