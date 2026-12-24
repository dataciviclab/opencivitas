-- mart_indicatori.sql — Distribuzione nazionale per anno × ambito × indicatore.
--
-- Solo comuni e indicatori (IND). Una riga per (anno, ambito, indicatore) con
-- statistiche sui valori numerici, perimetro dell'anno, copertura esplicita e
-- conteggio dei valori non numerici conservati nel clean (vuoti/testo).
-- Assorbe la serie nazionale dei vecchi core_serie.

WITH comuni AS (
  SELECT
    anno,
    ambito,
    indicatore,
    username,
    valore_num,
    stato_valore,
    descrizione_indicatore
  FROM clean_input
  WHERE tipo_indicatore = 'IND'
    AND livello_territoriale = 'comune'
),
perimetro AS (
  SELECT
    anno,
    COUNT(DISTINCT username) AS n_comuni_perimetro
  FROM comuni
  GROUP BY anno
),
pairs AS (
  SELECT
    anno,
    ambito,
    indicatore,
    MAX(descrizione_indicatore) AS descrizione
  FROM comuni
  GROUP BY anno, ambito, indicatore
),
numerici AS (
  SELECT
    anno,
    ambito,
    indicatore,
    COUNT(*) AS n_comuni,
    ROUND(AVG(valore_num), 4) AS media,
    ROUND(MEDIAN(valore_num), 4) AS mediana,
    ROUND(STDDEV(valore_num), 4) AS dev_std,
    ROUND(MIN(valore_num), 4) AS minimo,
    ROUND(MAX(valore_num), 4) AS massimo,
    ROUND(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY valore_num), 4) AS q25,
    ROUND(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY valore_num), 4) AS q75
  FROM comuni
  WHERE valore_num IS NOT NULL
  GROUP BY anno, ambito, indicatore
),
mancanti AS (
  SELECT
    anno,
    ambito,
    indicatore,
    COUNT(*) FILTER (WHERE stato_valore = 'vuoto') AS n_valori_vuoti,
    COUNT(*) FILTER (WHERE stato_valore = 'testo') AS n_valori_testo
  FROM comuni
  GROUP BY anno, ambito, indicatore
)
SELECT
  p.anno,
  p.ambito,
  p.indicatore,
  COALESCE(n.n_comuni, 0) AS n_comuni,
  per.n_comuni_perimetro,
  ROUND(100.0 * COALESCE(n.n_comuni, 0) / per.n_comuni_perimetro, 1) AS copertura_pct,
  m.n_valori_vuoti,
  m.n_valori_testo,
  n.media,
  n.mediana,
  n.dev_std,
  n.minimo,
  n.massimo,
  n.q25,
  n.q75,
  p.descrizione
FROM pairs p
JOIN perimetro per USING (anno)
LEFT JOIN numerici n USING (anno, ambito, indicatore)
LEFT JOIN mancanti m USING (anno, ambito, indicatore)
ORDER BY p.anno, p.ambito, p.indicatore
