-- mart_indicatori_core_regioni.sql — sintesi regionale dei tre indicatori core.
-- Una riga per anno × regione × indicatore; base per mappe tematiche.

WITH base AS (
  SELECT
    anno,
    regione,
    username,
    CASE
      WHEN indicatore LIKE 'RACC_DIFFER_PERC%' THEN 'raccolta_differenziata'
      WHEN indicatore = 'M_SPAZI_TOT_P' THEN 'spazi_scolastici'
      WHEN indicatore = 'PERC_COPERTURA_SOC' THEN 'servizi_sociali'
    END AS indicatore_core,
    valore_num
  FROM clean_input
  WHERE livello_territoriale = 'comune'
    AND join_enti_ok
    AND tipo_indicatore = 'IND'
    AND valore_num IS NOT NULL
    AND regione IS NOT NULL
    AND (
      indicatore LIKE 'RACC_DIFFER_PERC%'
      OR indicatore = 'M_SPAZI_TOT_P'
      OR indicatore = 'PERC_COPERTURA_SOC'
    )
),
totali AS (
  SELECT anno, regione, COUNT(DISTINCT username) AS n_comuni_regione
  FROM clean_input
  WHERE livello_territoriale = 'comune'
    AND join_enti_ok
    AND tipo_indicatore = 'IND'
    AND regione IS NOT NULL
  GROUP BY anno, regione
)
SELECT
  b.anno,
  b.regione,
  b.indicatore_core AS indicatore,
  COUNT(*) AS n_comuni,
  ROUND(100.0 * COUNT(*) / t.n_comuni_regione, 1) AS copertura_pct,
  ROUND(AVG(b.valore_num), 4) AS media,
  ROUND(MEDIAN(b.valore_num), 4) AS mediana
FROM base b
JOIN totali t USING (anno, regione)
GROUP BY b.anno, b.regione, b.indicatore_core, t.n_comuni_regione
ORDER BY b.indicatore_core, b.anno, b.regione
