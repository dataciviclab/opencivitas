# opencivitas-indicatori

**Dataset EAV multi-ambito degli indicatori di performance dei comuni italiani.**

Fonte: [OpenCivitas](https://www.opencivitas.it/) (ANCI/Sogei).

## Schema (clean)

Formato EAV arricchito con geografia, descrizioni e codice ISTAT del comune.

| Colonna | Tipo | Note |
|---|---|---|
| `username` | VARCHAR | Codice ente Sogei (chiave) |
| `anno` | INTEGER | 2017-2023 (escluso 2020) |
| `ambito` | VARCHAR | Servizio: `amministrazione`, `istruzione`, `polizia_locale`, `rifiuti`, `sociale_asili_nido`, `viabilita_territorio`, `servizi_totali` |
| `indicatore` | VARCHAR | Nome indicatore (es. `COPERTURA_NID_NEW`) |
| `valore_num` | DOUBLE | Valore numerico |
| `descrizione_indicatore` | VARCHAR | Descrizione leggibile (da glossario) |
| `tipo_indicatore` | VARCHAR | IND/DET/COD |
| `categoria_indicatore` | VARCHAR | Categoria (da glossario) |
| `funzione_indicatore` | VARCHAR | Funzione (da glossario) |
| `denominazione` | VARCHAR | Nome ente |
| `provincia` | VARCHAR | Codice provincia (3 cifre) |
| `regione` | VARCHAR | Nome regione |
| `regione_istat_cod` | INTEGER | Codice ISTAT regione |
| `codice_istat` | VARCHAR | Codice ISTAT comune (6 cifre, nullable) da `comuni_master` |
| `codice_catastale` | VARCHAR | Codice catastale (nullable) da `comuni_master` |
| `sigla_provincia` | VARCHAR | Sigla provincia (nullable) da `comuni_master` |
| `join_comuni_master_ok` | BOOLEAN | TRUE se `codice_istat` è agganciato |
| `join_enti_ok` | BOOLEAN | TRUE se l'ente è nell'anagrafica 2025 |
| `join_metadati_ok` | BOOLEAN | TRUE se l'indicatore ha descrizione nel glossario |
| `livello_territoriale` | VARCHAR | `comune` / `regione` / `nazionale` / `altro` |

## Copertura

- **6 anni**: 2017, 2018, 2019, 2021, 2022, 2023 (2020 assente)
- **7 ambiti** tematici per anno
- **~280 indicatori** per anno (media)
- **~19M righe** clean (6 anni)
- **~90% comuni italiani** coperti (RSO)

## Support dataset

| Support | Ruolo |
|---|---|
| `opencivitas_fsc_enti_rso` | Anagrafica enti 2025 (username → denominazione/provincia/regione) + lookup `comuni_master` per `codice_istat` |
| `opencivitas_glossario` | Dizionario indicatori (IND), determinanti (DET), codici (COD) |
| `comuni_master` (esterno) | Snapshot 2026 da `dataset-incubator`, usato dal support enti per codice ISTAT/catastale |

## Pipeline

1. `preprocess.py {year} raw_input.csv` — scarica i 7 CSV ambito dal portale, li unisce in EAV
2. `sql/clean.sql` — normalizza valori, join enti + glossario
3. Mart:
   - **`mart_indicatori`**: statistiche per anno × ambito × indicatore (soli comuni)
   - **`mart_comuni`**: pivot comuni × anno con geografia, benchmark e fasce popolazione
   - **`mart_indicatori_core_serie`**: serie annuale dei tre indicatori core, perimetro `join_enti_ok`
   - **`mart_indicatori_core_regioni`**: sintesi regionale dei tre indicatori core, stesso perimetro

## Qualità

- Drop 9-14%: valori testuali/vuoti attesi
- Glossario coperto: ~100% (dal 23/12/2026 anche `servizi_totali` 2018)
- `codice_istat`: nullable, con `join_comuni_master_ok` (snapshot 2026; mancano i comuni fusi/soppressi o con varianti di nome)
- `mart_comuni` conserva anche i comuni non agganciati all'anagrafica 2025 (`join_enti_ok = false`): filtrare `join_enti_ok = true` se serve la geografia
