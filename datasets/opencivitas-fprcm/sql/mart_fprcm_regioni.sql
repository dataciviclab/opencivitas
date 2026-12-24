-- mart_fprcm_regioni.sql — sintesi regionale FPRCM per gli enti di area vasta RSO.
-- Una riga per anno × regione; base per mappe territoriali.

SELECT
  anno,
  regione,
  MAX(regione_istat_cod) AS regione_istat_cod,
  COUNT(*) AS n_enti,
  SUM(popolazione) AS popolazione,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(capacita_fiscale) / SUM(popolazione)
    ELSE NULL
  END AS capacita_fiscale_procapite,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(fabbisogni_standard) / SUM(popolazione)
    ELSE NULL
  END AS fabbisogni_standard_procapite,
  CASE
    WHEN SUM(popolazione) > 0 THEN SUM(totale_contributi_fondi_correnti) / SUM(popolazione)
    ELSE NULL
  END AS contributi_correnti_procapite
FROM clean_input
WHERE join_enti_ok
  AND livello_ente = 'ente_area_vasta'
  AND regione IS NOT NULL
GROUP BY anno, regione
ORDER BY anno, regione
