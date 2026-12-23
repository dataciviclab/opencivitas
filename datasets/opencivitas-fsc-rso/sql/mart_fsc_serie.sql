-- mart_fsc_serie.sql — serie annuale FSC per i comuni RSO con geografia.
-- Una riga per anno; base per KPI e serie delle schede Explorer.

SELECT
  anno,
  COUNT(*) AS n_comuni,
  SUM(popolazione) AS popolazione,
  SUM(dotazione_finale_fsc) AS fsc_totale,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(dotazione_finale_fsc) / SUM(popolazione)
    ELSE NULL
  END AS fsc_procapite,
  SUM(capacita_fiscale) AS capacita_fiscale_totale,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(capacita_fiscale) / SUM(popolazione)
    ELSE NULL
  END AS capacita_fiscale_procapite,
  SUM(fondo_perequativo) AS fondo_perequativo_totale,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(fondo_perequativo) / SUM(popolazione)
    ELSE NULL
  END AS fondo_perequativo_procapite,
  ROUND(100.0 * COUNT(*) FILTER (WHERE fondo_perequativo < 0) / COUNT(*), 2) AS quota_contribuenti_netti
FROM clean_input
WHERE livello_territoriale = 'comune'
  AND join_enti_ok
GROUP BY anno
ORDER BY anno
