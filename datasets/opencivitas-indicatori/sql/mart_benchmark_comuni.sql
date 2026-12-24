-- mart_benchmark_comuni.sql — Benchmark nazionale per comune × anno × indicatore.
--
-- Una riga per (anno, username, indicatore) con valore del comune e reference
-- nazionale calcolata sugli stessi dati (tutti i comuni con valore presente):
-- media, mediana, quartili, percentile e delta vs media.
-- `indicatore` usa i nomi colonna di mart_comuni (es. raccolta_differenziata_pct).
-- Popolazione, fascia e geografia completa restano in mart_comuni.

WITH pivotted AS (
  SELECT
    username,
    anno,
    MAX(CASE WHEN indicatore LIKE 'RACC_DIFFER_PERC%' THEN valore_num END) AS raccolta_differenziata_pct,
    MAX(CASE WHEN indicatore LIKE 'RIFIUTI_URBANI%P_KG%' THEN valore_num END) AS rifiuti_kg_proab,
    MAX(CASE WHEN indicatore LIKE 'M_REFEZIONE_PERC%' THEN valore_num END) AS mensa_scolastica_pct,
    MAX(CASE WHEN indicatore LIKE 'M_SPAZI_TOT_P%' THEN valore_num END) AS mq_scuole_per_ab,
    MAX(CASE WHEN indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%' THEN valore_num END) AS trasporti_scuola_pct,
    MAX(CASE WHEN indicatore LIKE 'SUPERF_TOT_C%' THEN valore_num END) AS nido_mq_per_utente,
    MAX(CASE WHEN indicatore = 'PERC_COPERTURA_SOC' THEN valore_num END) AS servizi_sociali_pct,
    MAX(CASE WHEN indicatore LIKE 'ISTAT_GENER_STRADE_INTER_KM%' THEN valore_num END) AS strade_interne_km,
    MAX(CASE WHEN indicatore LIKE 'INCIDENTI_PM%' THEN valore_num END) AS incidenti_per1000ab,
    MAX(CASE WHEN indicatore LIKE 'DIPENDENTI_X1000AB%' AND ambito = 'amministrazione' THEN valore_num END) AS dipendenti_per1000ab,
    MAX(CASE WHEN indicatore LIKE 'REDDITO_MEAN%' THEN valore_num END) AS reddito_medio,
    MAX(CASE WHEN indicatore LIKE 'INCID_POP_STRA_MEAN%' THEN valore_num END) AS pop_straniera_pct,
    MAX(CASE WHEN indicatore LIKE 'INCID_OLTRE_75_MEAN%' THEN valore_num END) AS ultra75enni_pct,
    MAX(CASE WHEN indicatore LIKE 'IND_POP02_SU_POPTOT_PCT%' THEN valore_num END) AS bambini0_2_pct,
    MAX(CASE WHEN indicatore LIKE 'INCIDENZA_POP_3_14_PERC%' THEN valore_num END) AS pop_3_14_pct
  FROM clean_input
  WHERE tipo_indicatore = 'IND'
    AND valore_num IS NOT NULL
    AND livello_territoriale = 'comune'
  GROUP BY username, anno
),
unpivoted AS (
  SELECT username, anno, indicatore, valore
  FROM pivotted
  UNPIVOT (
    valore FOR indicatore IN (
      raccolta_differenziata_pct,
      rifiuti_kg_proab,
      mensa_scolastica_pct,
      mq_scuole_per_ab,
      trasporti_scuola_pct,
      nido_mq_per_utente,
      servizi_sociali_pct,
      strade_interne_km,
      incidenti_per1000ab,
      dipendenti_per1000ab,
      reddito_medio,
      pop_straniera_pct,
      ultra75enni_pct,
      bambini0_2_pct,
      pop_3_14_pct
    )
  )
  WHERE valore IS NOT NULL
),
stats AS (
  SELECT
    anno,
    indicatore,
    COUNT(*) AS n_comuni,
    AVG(valore) AS media_nazionale,
    MEDIAN(valore) AS mediana_nazionale,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY valore) AS q25_nazionale,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY valore) AS q75_nazionale
  FROM unpivoted
  GROUP BY anno, indicatore
)
SELECT
  u.anno,
  u.username,
  e.denominazione AS comune,
  e.regione,
  e.regione_istat_cod,
  e.codice_istat,
  u.indicatore,
  ROUND(u.valore, 4) AS valore,
  s.n_comuni,
  ROUND(s.media_nazionale, 4) AS media_nazionale,
  ROUND(s.mediana_nazionale, 4) AS mediana_nazionale,
  ROUND(s.q25_nazionale, 4) AS q25_nazionale,
  ROUND(s.q75_nazionale, 4) AS q75_nazionale,
  ROUND(PERCENT_RANK() OVER (PARTITION BY u.anno, u.indicatore ORDER BY u.valore), 4) AS percentile,
  ROUND(u.valore - s.media_nazionale, 4) AS delta_vs_media,
  CASE
    WHEN s.media_nazionale <> 0
      THEN ROUND((u.valore - s.media_nazionale) / s.media_nazionale * 100, 1)
  END AS delta_vs_media_pct
FROM unpivoted u
JOIN stats s USING (anno, indicatore)
LEFT JOIN read_parquet('{support.opencivitas_fsc_enti_rso.mart}') e
  ON u.username = e.username
ORDER BY u.anno, u.indicatore, u.username
