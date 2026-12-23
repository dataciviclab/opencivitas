-- mart_determinanti_regioni.sql — sintesi regionale dei determinanti sui comuni.
-- Una riga per anno × regione; mediane sui comuni per mappe territoriali.

SELECT
  anno,
  regione,
  COUNT(*) AS n_comuni,
  ROUND(MEDIAN(spesa_standard_procapite), 2) AS spesa_standard_procapite_mediana,
  ROUND(MEDIAN(spesa_storica_procapite), 2) AS spesa_storica_procapite_mediana,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_non_valutabile = 1) / COUNT(*), 2) AS quota_non_valutabile
FROM clean_input
WHERE livello_territoriale = 'comune'
  AND join_enti_ok
  AND regione IS NOT NULL
GROUP BY anno, regione
ORDER BY anno, regione
