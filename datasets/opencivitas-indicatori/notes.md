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
  → converte valore (decimale , → .) in valore_num; conserva valore_raw e
    stato_valore (numerico / vuoto / testo) per TUTTE le righe della fonte
  → LEFT JOIN enti su username (denominazione, provincia, regione)
  → LEFT JOIN glossario su (codice_indicatore, anno, ambito)
  
mart_comuni
  → pivot comuni × anno, geografia da anagrafica 2025, popolazione FSC con
    popolazione_fonte, fascia popolazione e n_indicatori_presenti
  → 15 indicatori, inclusi servizi sociali (PERC_COPERTURA_SOC)
  → include join_enti_ok (false per comuni non presenti nell'anagrafica 2025)
  → codice_istat, codice_catastale, sigla_provincia da lookup comuni_master
    (snapshot 2026, nullable) con join_comuni_master_ok

mart_benchmark_comuni
  → benchmark nazionale long per anno × comune × indicatore:
    valore, n_comuni, media/mediana/quartili nazionali, percentile, delta vs media
  → gli indicatori usano gli stessi nomi colonna di mart_comuni

mart_indicatori
  → statistiche per anno × ambito × indicatore sui valori numerici dei comuni,
    con n_comuni_perimetro, copertura_pct, n_valori_vuoti, n_valori_testo, descrizione
  → filtro livello_territoriale = 'comune' (niente regioni/ITALIA/aree)
  → assorbe la vecchia serie nazionale core_serie

mart_indicatori_regioni
  → sintesi regionale per anno × regione × ambito × indicatore su tutti gli IND
    (non più solo i 3 del brief), perimetro join_enti_ok
  → regione_istat_cod, n_comuni, n_comuni_perimetro, copertura_pct,
    n_valori_vuoti, n_valori_testo, media, mediana

mart_comune_anno
  → pannello cross-domain comune × anno (6 anni: 2017–2019, 2021–2023)
  → FSC da mart_compose_comuni (NULL nel 2019, flag ha_fsc), determinanti da
    mart_determinanti (flag ha_determinanti), 3 indicatori core del brief
  → popolazione_fonte, fascia_popolazione, regime_metodo, flag ha_*;
    per analisi finanza × servizi filtrare ha_fsc = true (5 anni)
  → pannello descrittivo, nessun giudizio di efficienza
```

## Support dataset

| Nome | Ruolo | Note |
|---|---|---|
| `opencivitas_fsc_enti_rso` | Anagrafica enti 2025 | username → denominazione/provincia/regione; include 16 righe aggregate `ZZ999` |
| `opencivitas_glossario` | Dizionario | 3 fogli per anno: IND + DET + COD; dal 23/12/2026 include anche il metadato 2018 `servizi_totali` |
| `fsc_rso` (dataset) | Dipendenza cross-dataset | fornisce `mart_compose_comuni` a `mart_comuni` e `mart_comune_anno` (anni overlap 2017, 2018, 2021, 2022, 2023) |
| `determinanti` (dataset) | Dipendenza cross-dataset | fornisce `mart_determinanti` a `mart_comune_anno` (2017–2019, 2021–2023) |

## Qualità

- Il clean conserva **tutte** le righe della fonte (valore numerico, vuoto o testo): `valore_num` è nullable, `valore_raw` contiene il valore originale, `stato_valore` è `numerico` / `vuoto` / `testo`. I MART usano i soli numerici e riportano `n_valori_vuoti` e `n_valori_testo`; la copertura è calcolata sui valori numerici.
- Enti con geografia: 6.511 nel 2017, 6.557 nel 2023 (`join_enti_ok=false` per i comuni non presenti nell'anagrafica 2025)
- Glossario coperto: ~100% (il metadato 2018 `servizi_totali` è stato recuperato dal portale; `join_metadati_ok=false` 2018 → 0 dopo il rebuild)
- Duplicati: 0 (sulla chiave username+anno+ambito+indicatore)
- Righe aggregate (regioni/ITALIA) presenti nella fonte: marchiate nel clean con
  `livello_territoriale`; `mart_comuni` e i mart Explorer usano solo `comune`
- `mart_comuni` conserva anche i comuni non agganciati all'anagrafica 2025:
  chi legge il mart deve filtrare `join_enti_ok = true` se serve la geografia
- `codice_istat` comunale: esposto in clean/mart dal lookup `comuni_master` (snapshot 2026) tramite `opencivitas_fsc_enti_rso`; nullable con `join_comuni_master_ok` (6.554/6.557 comuni nel 2025; fuori `CASTEGNERO`, `LIRIO`, `NANTO`). Resta nullo per i comuni non agganciati all'anagrafica 2025; non usarlo come chiave obbligatoria né per join esterni senza gestire i NULL

## Limiti serie in `mart_comuni`

Unità: salvo diversa indicazione, `*_pct` sono percentuali nella fonte (0–100),
`mq_scuole_per_ab` mq per abitante 3–14 anni, `nido_mq_per_utente` mq per utente,
`rifiuti_kg_proab` kg/abitante, `incidenti_per1000ab` e `dipendenti_per1000ab`
per 1.000 abitanti, `reddito_medio` reddito imponibile medio (€), le altre quote
di popolazione in %. Alcune metriche hanno valori >100% nella fonte
(`mensa_scolastica_pct` max 243,6; `trasporti_scuola_pct` max 300) e non vanno
lette come quote pure senza verifica della definizione.

Metriche derivate dal pivot di indicatori con discontinuità nella fonte; non usarle in serie storiche senza caveat:

- `nido_mq_per_utente` (`SUPERF_TOT_C`): 2017 mediana 0 e 2018 solo 0/NaN (4.391 valori, tutti zeri); confrontabile solo dal 2019.
- `bambini0_2_pct` (`IND_POP02_SU_POPTOT_PCT`): valori 2017–2021 ~0,18% con molti zeri, 2022–2023 ~1,85% senza zeri (cambio di scala/definizione nella fonte).
- `dipendenti_per1000ab` (`DIPENDENTI_X1000AB`, ambito amministrazione): mediana 2,64 nel 2021 → 1,92 nel 2022 e zeri 141 → 1.899 (discontinuità nella fonte).
- `rifiuti_kg_proab`: nel 2018 il codice fonte è `RIFIUTI_URBANI_2018_P_KG` (recuperato dal pivot); valori coerenti con 2017 e 2019.

## Placeholder toolkit

- `{root}` → output root (es. `.../dataset-incubator/out`)
- `{year}` → anno corrente del candidate
- `{support.*.mart}` → mart del support dataset
