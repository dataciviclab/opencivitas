-- mart_indicatori_regioni.sql — Distribuzione regionale per anno × regione × indicatore.
--
-- Generalizza il vecchio core_regioni a tutti gli indicatori IND sui comuni con
-- geografia (join_enti_ok). Una riga per (anno, regione, ambito, indicatore) con
-- statistiche sui valori numerici, perimetro regionale, copertura e conteggio
-- dei valori non numerici conservati nel clean (vuoti/testo).
-- `regione_istat_cod` è il codice regione (join stabile, non solo nome).

WITH base AS (
  SELECT
    anno,
    regione,
    username,
    ambito,
    indicatore,
    valore_num,
    stato_valore,
    descrizione_indicatore
  FROM clean_input
  WHERE tipo_indicatore = 'IND'
    AND livello_territoriale = 'comune'
    AND join_enti_ok
    AND regione IS NOT NULL
),
perimetro AS (
  SELECT
    anno,
    regione,
    MAX(CASE WHEN regione_istat_cod > 0 THEN regione_istat_cod END) AS regione_istat_cod,
    COUNT(DISTINCT username) AS n_comuni_perimetro
  FROM clean_input
  WHERE tipo_indicatore = 'IND'
    AND livello_territoriale = 'comune'
    AND join_enti_ok
    AND regione IS NOT NULL
  GROUP BY anno, regione
),
pairs AS (
  SELECT
    anno,
    regione,
    ambito,
    indicatore,
    MAX(descrizione_indicatore) AS descrizione
  FROM base
  GROUP BY anno, regione, ambito, indicatore
),
numerici AS (
  SELECT
    anno,
    regione,
    ambito,
    indicatore,
    COUNT(*) AS n_comuni,
    ROUND(AVG(valore_num), 4) AS media,
    ROUND(MEDIAN(valore_num), 4) AS mediana
  FROM base
  WHERE valore_num IS NOT NULL
  GROUP BY anno, regione, ambito, indicatore
),
mancanti AS (
  SELECT
    anno,
    regione,
    ambito,
    indicatore,
    COUNT(*) FILTER (WHERE stato_valore = 'vuoto') AS n_valori_vuoti,
    COUNT(*) FILTER (WHERE stato_valore = 'testo') AS n_valori_testo
  FROM base
  GROUP BY anno, regione, ambito, indicatore
)
SELECT
  p.anno,
  p.regione,
  per.regione_istat_cod,
  p.ambito,
  p.indicatore,
  COALESCE(n.n_comuni, 0) AS n_comuni,
  per.n_comuni_perimetro,
  ROUND(100.0 * COALESCE(n.n_comuni, 0) / per.n_comuni_perimetro, 1) AS copertura_pct,
  m.n_valori_vuoti,
  m.n_valori_testo,
  n.media,
  n.mediana,
  p.descrizione
FROM pairs p
JOIN perimetro per USING (anno, regione)
LEFT JOIN numerici n USING (anno, regione, ambito, indicatore)
LEFT JOIN mancanti m USING (anno, regione, ambito, indicatore)
ORDER BY p.anno, p.regione, p.ambito, p.indicatore
