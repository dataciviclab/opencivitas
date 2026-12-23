-- clean.sql — Determinanti OpenCivitas: spesa standard + performance scores + determinanti
-- Input: raw_input.csv (CSV wide da preprocess.py, generato dal RDF XML)
-- Output: wide con username, geografia, spesa standard/storica, performance, determinanti
--
-- Le colonne variano tra anni (84-98). DuckDB legge solo quelle presenti.
-- Normalizziamo i nomi colonne e uniamo con anagrafica enti.

WITH parsed AS (
  SELECT
    normalize_string("usr") AS username,
    -- Spesa standard (dotazione) — RDF usa punto come decimale
    TRY_CAST("FST_RIPROPORZIONATO_BI" AS DOUBLE) AS spesa_standard,
    TRY_CAST("FST_RIPROPORZIONATO_BI_PROAB" AS DOUBLE) AS spesa_standard_procapite,
    -- Spesa storica
    TRY_CAST("SPESA_STORICA" AS DOUBLE) AS spesa_storica,
    TRY_CAST("SPESA_STORICA_PROAB" AS DOUBLE) AS spesa_storica_procapite,
    -- Performance scores (0-10)
    TRY_CAST("POSIZIONE_OUTPUT_PERC_TOT" AS DOUBLE) AS livello_servizi,
    TRY_CAST("POSIZIONE_SPESA_PERC_TOT" AS DOUBLE) AS livello_spesa,
    -- Coordinate performance (-5 a +5)
    TRY_CAST("COORD_OUT" AS DOUBLE) AS coord_servizi,
    TRY_CAST("COORD_SPESA" AS DOUBLE) AS coord_spesa,
    -- Quadrant flags
    TRY_CAST("FL_SPESA_PIU_OUT_PIU" AS DOUBLE) AS flag_spesa_su_servizi_su,
    TRY_CAST("FL_SPESA_PIU_OUT_MENO" AS DOUBLE) AS flag_spesa_su_servizi_giu,
    TRY_CAST("FL_SPESA_MENO_OUT_MENO" AS DOUBLE) AS flag_spesa_giu_servizi_giu,
    TRY_CAST("FL_SPESA_MENO_OUT_PIU" AS DOUBLE) AS flag_spesa_giu_servizi_su,
    TRY_CAST("FL_NO_VALUTABILE" AS DOUBLE) AS flag_non_valutabile,
    -- Costo del lavoro
    TRY_CAST("COSTO_LAVORO_PROAB" AS DOUBLE) AS costo_lavoro_procapite,
    TRY_CAST("DIPENDENTI_X1000AB" AS DOUBLE) AS dipendenti_x1000ab,
    -- Confronto
    TRY_CAST("DIFF_OUT_PERC_TOT" AS DOUBLE) AS diff_servizi_pct,
    -- Determinanti demografiche/socio-economiche (colonne F_*)
    -- NOTA: F_POP_C non esiste nei dati 2015-2016, TRY_CAST restituirà NULL
    TRY_CAST("F_POP_C" AS DOUBLE) AS det_popolazione,
    TRY_CAST("F_DENSITA_MEAN" AS DOUBLE) AS det_densita,
    TRY_CAST("F_INCID_OLTRE_75_MEAN" AS DOUBLE) AS det_ultra_75,
    TRY_CAST("F_INCID_POP_STRA_MEAN" AS DOUBLE) AS det_pop_straniera,
    TRY_CAST("F_INCID_15_64_MEAN" AS DOUBLE) AS det_pop_15_64,
    TRY_CAST("F_INCID_65_74_MEAN" AS DOUBLE) AS det_pop_65_74,
    TRY_CAST("F_DEPRIVAZIONE_MEAN" AS DOUBLE) AS det_deprivazione,
    TRY_CAST("F_DIFF_PENDOLARI_N_P" AS DOUBLE) AS det_pendolari,
    TRY_CAST("F_IMMOBILI_TOTALI_P" AS DOUBLE) AS det_immobili,
    TRY_CAST("F_CONTESTO" AS DOUBLE) AS det_fattore_contesto
  FROM raw_input
  WHERE normalize_string("usr") IS NOT NULL
),
enti AS (
  SELECT *
  FROM read_parquet('{support.opencivitas_fsc_enti_rso.mart}')
),
-- Fallback per username troncati nella fonte RDF: alcuni comuni (capoluoghi)
-- hanno `usr` senza prefisso provincia (es. 049SIF11OP invece di NA049SIF11OP).
-- Chiave = username senza lettere iniziali, tenuta solo se non ambigua.
enti_norm AS (
  SELECT
    username,
    regexp_replace(username, '^[A-Z]+', '') AS k,
    denominazione, provincia, regione, regione_istat_cod,
    codice_istat, codice_catastale, sigla_provincia, join_comuni_master_ok
  FROM enti
  WHERE username NOT LIKE 'ZZ999%'
  QUALIFY count(*) OVER (PARTITION BY regexp_replace(username, '^[A-Z]+', '')) = 1
)
SELECT
  {year} AS anno,
  COALESCE(e.username, en.username, p.username) AS username,
  p.username AS username_fonte,
  COALESCE(e.denominazione, en.denominazione) AS comune,
  COALESCE(e.provincia, en.provincia) AS provincia,
  COALESCE(e.regione, en.regione) AS regione,
  COALESCE(e.regione_istat_cod, en.regione_istat_cod) AS regione_istat_cod,
  COALESCE(e.codice_istat, en.codice_istat) AS codice_istat,
  COALESCE(e.codice_catastale, en.codice_catastale) AS codice_catastale,
  COALESCE(e.sigla_provincia, en.sigla_provincia) AS sigla_provincia,
  COALESCE(e.join_comuni_master_ok, en.join_comuni_master_ok, FALSE) AS join_comuni_master_ok,
  -- Spesa standard vs storica
  p.spesa_standard,
  p.spesa_standard_procapite,
  p.spesa_storica,
  p.spesa_storica_procapite,
  -- Rapporto spesa standard / storica
  CASE
    WHEN p.spesa_storica > 0 THEN p.spesa_standard / p.spesa_storica
    ELSE NULL
  END AS rapporto_standard_storico,
  -- Performance
  p.livello_servizi,
  p.livello_spesa,
  p.coord_servizi,
  p.coord_spesa,
  -- Quadrant
  p.flag_spesa_su_servizi_su,
  p.flag_spesa_su_servizi_giu,
  p.flag_spesa_giu_servizi_giu,
  p.flag_spesa_giu_servizi_su,
  p.flag_non_valutabile,
  -- Costo lavoro
  p.costo_lavoro_procapite,
  p.dipendenti_x1000ab,
  p.diff_servizi_pct,
  -- Determinanti
  p.det_popolazione,
  p.det_densita,
  p.det_ultra_75,
  p.det_pop_straniera,
  p.det_pop_15_64,
  p.det_pop_65_74,
  p.det_deprivazione,
  p.det_pendolari,
  p.det_immobili,
  p.det_fattore_contesto,
  -- Livello territoriale: la fonte include righe aggregate (regioni, ITALIA,
  -- aree) mescolate ai comuni. Le marchiamo per non sommarle per errore.
  CASE
    WHEN p.username LIKE 'ZZ999ITA%' THEN 'nazionale'
    WHEN p.username LIKE 'ZZ999REG%' THEN 'regione'
    WHEN p.username LIKE 'ZZ999%' THEN 'altro'
    ELSE 'comune'
  END AS livello_territoriale,
  -- Join quality
  (e.username IS NOT NULL OR en.username IS NOT NULL) AS join_enti_ok
FROM parsed p
LEFT JOIN enti e ON p.username = e.username
LEFT JOIN enti_norm en
  ON e.username IS NULL
  AND regexp_matches(p.username, '^[0-9]{3}SIF')
  AND regexp_replace(p.username, '^[A-Z]+', '') = en.k
WHERE p.username IS NOT NULL
ORDER BY regione, provincia, comune
