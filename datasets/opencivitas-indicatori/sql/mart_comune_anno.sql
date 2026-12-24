-- mart_comune_anno.sql — Pannello cross-domain comune × anno (finanza + determinanti + servizi).
--
-- Una riga per comune × anno (2017, 2018, 2019, 2021, 2022, 2023).
-- La componente FSC è NULL nel 2019 (FSC non pubblicato) ed è segnalata da
-- `ha_fsc`; le analisi finanza × servizi usano i 5 anni con `ha_fsc = true`.
-- Le misure FSC e determinanti vengono dai rispettivi MART; i 3 indicatori
-- core del brief sono ricalcolati da clean_input. Pannello descrittivo:
-- non produce giudizi di efficienza.

WITH comuni AS (
  SELECT
    username,
    anno,
    MAX(denominazione) AS comune,
    MAX(provincia) AS provincia,
    MAX(regione) AS regione,
    MAX(regione_istat_cod) AS regione_istat_cod,
    MAX(codice_istat) AS codice_istat,
    MAX(codice_catastale) AS codice_catastale,
    MAX(sigla_provincia) AS sigla_provincia,
    MAX(join_comuni_master_ok) AS join_comuni_master_ok,
    MAX(join_enti_ok) AS join_enti_ok,
    MAX(CASE WHEN indicatore LIKE 'RACC_DIFFER_PERC%' THEN valore_num END) AS raccolta_differenziata_pct,
    MAX(CASE WHEN indicatore LIKE 'M_SPAZI_TOT_P%' THEN valore_num END) AS mq_scuole_per_ab,
    MAX(CASE WHEN indicatore = 'PERC_COPERTURA_SOC' THEN valore_num END) AS servizi_sociali_pct
  FROM clean_input
  WHERE livello_territoriale = 'comune'
    AND tipo_indicatore = 'IND'
    AND valore_num IS NOT NULL
  GROUP BY username, anno
),
fsc AS (
  SELECT *
  FROM read_parquet(
    '{root}/data/mart/opencivitas_fsc_rso/*/mart_compose_comuni.parquet',
    union_by_name=true
  )
),
determinanti AS (
  SELECT *
  FROM read_parquet(
    '{root}/data/mart/opencivitas_determinanti/*/mart_determinanti.parquet',
    union_by_name=true
  )
)
SELECT
  c.anno,
  c.username,
  c.comune,
  c.provincia,
  c.regione,
  c.regione_istat_cod,
  c.codice_istat,
  c.codice_catastale,
  c.sigla_provincia,
  c.join_comuni_master_ok,
  c.join_enti_ok,
  f.username IS NOT NULL AS ha_fsc,
  d.username IS NOT NULL AS ha_determinanti,
  CASE WHEN f.username IS NOT NULL THEN 'fsc' END AS popolazione_fonte,
  f.popolazione,
  CASE
    WHEN f.popolazione IS NULL THEN 'N/D'
    WHEN f.popolazione < 1000 THEN '01_micro <1k'
    WHEN f.popolazione < 5000 THEN '02_piccolo 1-5k'
    WHEN f.popolazione < 15000 THEN '03_medio 5-15k'
    WHEN f.popolazione < 50000 THEN '04_grande 15-50k'
    ELSE '05_metro 50k+'
  END AS fascia_popolazione,
  -- Finanza FSC (NULL nel 2019)
  f.regime_metodo,
  f.neutralizzazione_rifiuti,
  f.roma_esclusa,
  f.capacita_fiscale,
  f.fondo_perequativo,
  f.dotazione_finale_fsc,
  f.imu_tasi_standard,
  f.totale_risorse_storiche,
  f.capacita_fiscale_procapite,
  f.fondo_perequativo_procapite,
  f.dotazione_finale_fsc_procapite,
  f.fabbisogno_standard,
  f.fabbisogno_standard_procapite,
  -- Determinanti / performance
  d.spesa_standard,
  d.spesa_standard_procapite,
  d.spesa_storica,
  d.spesa_storica_procapite,
  d.rapporto_standard_storico,
  d.livello_servizi,
  d.livello_spesa,
  d.quadrante,
  d.flag_non_valutabile,
  d.costo_lavoro_procapite,
  d.dipendenti_x1000ab,
  -- Servizi: 3 indicatori core del brief
  c.raccolta_differenziata_pct,
  c.mq_scuole_per_ab,
  c.servizi_sociali_pct
FROM comuni c
LEFT JOIN fsc f
  ON c.username = f.username
 AND c.anno = f.anno
LEFT JOIN determinanti d
  ON c.username = d.username
 AND c.anno = d.anno
ORDER BY c.regione, c.provincia, c.comune, c.anno
