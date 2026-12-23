-- mart_indicatori_core_serie.sql — serie annuale dei tre indicatori core del brief.
-- Una riga per anno × indicatore; statistiche sui soli comuni.

WITH base AS (
  SELECT
    anno,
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
    AND (
      indicatore LIKE 'RACC_DIFFER_PERC%'
      OR indicatore = 'M_SPAZI_TOT_P'
      OR indicatore = 'PERC_COPERTURA_SOC'
    )
),
totali AS (
  SELECT anno, COUNT(DISTINCT username) AS n_comuni_totali
  FROM clean_input
  WHERE livello_territoriale = 'comune'
    AND join_enti_ok
    AND tipo_indicatore = 'IND'
  GROUP BY anno
)
SELECT
  b.anno,
  b.indicatore_core AS indicatore,
  COUNT(*) AS n_comuni,
  ROUND(100.0 * COUNT(*) / t.n_comuni_totali, 1) AS copertura_pct,
  ROUND(ROUND(AVG(b.valore_num), 4), 4) AS media,
  ROUND(ROUND(MEDIAN(b.valore_num), 4), 4) AS mediana
FROM base b
JOIN totali t USING (anno)
GROUP BY b.anno, b.indicatore_core, t.n_comuni_totali
ORDER BY b.indicatore_core, b.anno
