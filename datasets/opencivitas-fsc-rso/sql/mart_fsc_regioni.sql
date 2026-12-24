-- mart_fsc_regioni.sql — sintesi regionale FSC: totali ufficiali + distribuzione comunale.
--
-- Due componenti esplicite nella stessa riga:
-- 1) totali e popolazione dalla riga aggregata ufficiale della fonte
--    (livello_territoriale = 'regione');
-- 2) misure di distribuzione (media e mediana comunale dei pro-capite, quota
--    contribuenti netti) sui comuni con geografia (join_enti_ok).
-- Una riga per anno × regione; `regione_istat_cod` derivato dalla geografia dei comuni.

WITH comuni AS (
  SELECT
    anno,
    regione,
    MAX(CASE WHEN regione_istat_cod > 0 THEN regione_istat_cod END) AS regione_istat_cod,
    COUNT(*) AS n_comuni,
    AVG(CASE WHEN popolazione <> 0 THEN dotazione_finale_fsc / popolazione END)
      AS fsc_procapite_media_comunale,
    MEDIAN(CASE WHEN popolazione <> 0 THEN dotazione_finale_fsc / popolazione END)
      AS fsc_procapite_mediana_comunale,
    AVG(CASE WHEN popolazione <> 0 THEN capacita_fiscale / popolazione END)
      AS capacita_fiscale_procapite_media_comunale,
    MEDIAN(CASE WHEN popolazione <> 0 THEN capacita_fiscale / popolazione END)
      AS capacita_fiscale_procapite_mediana_comunale,
    AVG(CASE WHEN popolazione <> 0 THEN fondo_perequativo / popolazione END)
      AS fondo_perequativo_procapite_media_comunale,
    MEDIAN(CASE WHEN popolazione <> 0 THEN fondo_perequativo / popolazione END)
      AS fondo_perequativo_procapite_mediana_comunale,
    ROUND(100.0 * COUNT(*) FILTER (WHERE fondo_perequativo < 0) / COUNT(*), 2)
      AS quota_contribuenti_netti
  FROM clean_input
  WHERE livello_territoriale = 'comune'
    AND join_enti_ok
    AND regione IS NOT NULL
  GROUP BY anno, regione
),
ufficiali AS (
  SELECT
    anno,
    regione,
    popolazione,
    dotazione_finale_fsc AS fsc_totale,
    capacita_fiscale AS capacita_fiscale_totale,
    fondo_perequativo AS fondo_perequativo_totale
  FROM clean_input
  WHERE livello_territoriale = 'regione'
    AND regione IS NOT NULL
)
SELECT
  u.anno,
  u.regione,
  c.regione_istat_cod,
  CASE WHEN u.anno >= 2021 THEN TRUE ELSE FALSE END AS neutralizzazione_rifiuti,
  CASE WHEN u.anno = 2026 THEN TRUE ELSE FALSE END AS roma_esclusa,
  CASE
    WHEN u.anno = 2026 THEN '2026_roma_esclusa'
    WHEN u.anno >= 2021 THEN '2021_2025_rifiuti_neutralizzati'
    ELSE '2017_2020_pre_neutralizzazione'
  END AS regime_metodo,
  c.n_comuni,
  u.popolazione,
  CASE WHEN u.popolazione > 0 THEN u.fsc_totale / u.popolazione END AS fsc_procapite,
  c.fsc_procapite_media_comunale,
  c.fsc_procapite_mediana_comunale,
  CASE WHEN u.popolazione > 0 THEN u.capacita_fiscale_totale / u.popolazione END
    AS capacita_fiscale_procapite,
  c.capacita_fiscale_procapite_media_comunale,
  c.capacita_fiscale_procapite_mediana_comunale,
  CASE WHEN u.popolazione > 0 THEN u.fondo_perequativo_totale / u.popolazione END
    AS fondo_perequativo_procapite,
  c.fondo_perequativo_procapite_media_comunale,
  c.fondo_perequativo_procapite_mediana_comunale,
  c.quota_contribuenti_netti
FROM ufficiali u
JOIN comuni c USING (anno, regione)
ORDER BY u.anno, u.regione
