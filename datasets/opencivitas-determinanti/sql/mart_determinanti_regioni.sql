-- mart_determinanti_regioni.sql — sintesi regionale dei determinanti sui comuni.
-- Una riga per anno × regione; mediane e medie sui comuni, quote dei quadranti.
-- `regione_istat_cod` è il codice della regione (join stabile, non solo nome).

SELECT
  anno,
  regione,
  MAX(regione_istat_cod) AS regione_istat_cod,
  COUNT(*) AS n_comuni,
  ROUND(AVG(spesa_standard_procapite), 2) AS spesa_standard_procapite_media,
  ROUND(MEDIAN(spesa_standard_procapite), 2) AS spesa_standard_procapite_mediana,
  ROUND(AVG(spesa_storica_procapite), 2) AS spesa_storica_procapite_media,
  ROUND(MEDIAN(spesa_storica_procapite), 2) AS spesa_storica_procapite_mediana,
  ROUND(AVG(livello_servizi), 2) AS livello_servizi_media,
  ROUND(AVG(livello_spesa), 2) AS livello_spesa_media,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_non_valutabile = 1) / COUNT(*), 2) AS quota_non_valutabile,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_spesa_su_servizi_su = 1) / COUNT(*), 2) AS quota_spesa_su_servizi_su,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_spesa_su_servizi_giu = 1) / COUNT(*), 2) AS quota_spesa_su_servizi_giu,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_spesa_giu_servizi_giu = 1) / COUNT(*), 2) AS quota_spesa_giu_servizi_giu,
  ROUND(100.0 * COUNT(*) FILTER (WHERE flag_spesa_giu_servizi_su = 1) / COUNT(*), 2) AS quota_spesa_giu_servizi_su
FROM clean_input
WHERE livello_territoriale = 'comune'
  AND join_enti_ok
  AND regione IS NOT NULL
GROUP BY anno, regione
ORDER BY anno, regione
