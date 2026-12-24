-- clean.sql — Anagrafica enti FSC 2025 + lookup codice ISTAT su comuni_master.
-- comuni_master è uno snapshot 2026 (dataset-incubator): il match è best-effort,
-- il codice ISTAT resta nullable e flagged con join_comuni_master_ok.

WITH enti AS (
  SELECT
    normalize_string("USERNAME") AS username,
    normalize_string("DENOMINAZIONE") AS denominazione,
    normalize_string("PROVINCIA") AS provincia,
    normalize_string("REGIONE_DES") AS regione,
    cast_int("REGIONE_ISTAT_COD") AS regione_istat_cod
  FROM raw_input
  WHERE normalize_string("USERNAME") IS NOT NULL
),
comuni AS (
  SELECT
    codice_istat,
    codice_catastale,
    cast_int(substr(codice_istat, 1, 3)) AS provincia_cod,
    upper(normalize_string(regexp_replace(
      replace(strip_accents(denominazione), '''', ''),
      '[^A-Za-z0-9]+', ' ', 'g'
    ))) AS denominazione_norm,
    upper(sigla_provincia) AS sigla_provincia,
    right(codice_istat, 3) AS ultime3
  FROM read_parquet('{support.comuni_master.path}')
),
match_nome AS (
  SELECT
    e.*,
    c.codice_istat AS _istat_nome,
    c.codice_catastale AS _catastale_nome,
    c.sigla_provincia AS _sigla_nome
  FROM enti e
  LEFT JOIN comuni c
    ON e.username NOT LIKE 'ZZ999%'
   AND upper(normalize_string(regexp_replace(
         replace(strip_accents(e.denominazione), '''', ''),
         '[^A-Za-z0-9]+', ' ', 'g'
       ))) = c.denominazione_norm
   AND cast_int(e.provincia) = c.provincia_cod
),
match_user AS (
  SELECT
    m.*,
    c.codice_istat AS _istat_user,
    c.codice_catastale AS _catastale_user,
    c.sigla_provincia AS _sigla_user
  FROM match_nome m
  LEFT JOIN comuni c
    ON m._istat_nome IS NULL
   AND m.username NOT LIKE 'ZZ999%'
   AND regexp_extract(m.username, '^([A-Z]{2})([0-9]{3})', 1) = c.sigla_provincia
   AND regexp_extract(m.username, '^([A-Z]{2})([0-9]{3})', 2) = c.ultime3
)
SELECT
  username,
  denominazione,
  provincia,
  regione,
  regione_istat_cod,
  COALESCE(_istat_nome, _istat_user) AS codice_istat,
  COALESCE(_catastale_nome, _catastale_user) AS codice_catastale,
  COALESCE(_sigla_nome, _sigla_user) AS sigla_provincia,
  COALESCE(_istat_nome, _istat_user) IS NOT NULL AS join_comuni_master_ok,
  CASE
    WHEN _istat_nome IS NOT NULL THEN 'nome_provincia'
    WHEN _istat_user IS NOT NULL THEN 'username'
    ELSE NULL
  END AS match_comuni_master
FROM match_user
