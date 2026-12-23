-- mart_fsc_regioni.sql — sintesi regionale FSC per i comuni RSO con geografia.
-- Una riga per anno × regione; base per mappe e ranking territoriali.

SELECT
  anno,
  regione,
  CASE WHEN anno >= 2021 THEN TRUE ELSE FALSE END AS neutralizzazione_rifiuti,
  CASE WHEN anno = 2026 THEN TRUE ELSE FALSE END AS roma_esclusa,
  CASE
    WHEN anno = 2026 THEN '2026_roma_esclusa'
    WHEN anno >= 2021 THEN '2021_2025_rifiuti_neutralizzati'
    ELSE '2017_2020_pre_neutralizzazione'
  END AS regime_metodo,
  COUNT(*) AS n_comuni,
  SUM(popolazione) AS popolazione,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(dotazione_finale_fsc) / SUM(popolazione)
    ELSE NULL
  END AS fsc_procapite,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(capacita_fiscale) / SUM(popolazione)
    ELSE NULL
  END AS capacita_fiscale_procapite,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(fondo_perequativo) / SUM(popolazione)
    ELSE NULL
  END AS fondo_perequativo_procapite,
  ROUND(100.0 * COUNT(*) FILTER (WHERE fondo_perequativo < 0) / COUNT(*), 2) AS quota_contribuenti_netti
FROM clean_input
WHERE livello_territoriale = 'comune'
  AND join_enti_ok
  AND regione IS NOT NULL
GROUP BY anno, regione
ORDER BY anno, regione
