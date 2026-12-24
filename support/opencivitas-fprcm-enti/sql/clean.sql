SELECT
  cast_bigint("CODICE_MINISTERO_INTERNO") AS codice_ministero_interno,
  normalize_string("USERNAME") AS username,
  normalize_string("ENTE") AS denominazione,
  normalize_string("ENTE_TIPOLOGIA") AS tipologia_ente,
  normalize_string("REGIONE_DES") AS regione,
  normalize_string("PROVINCIA_DES") AS provincia,
  normalize_string("COMUNE_ISTAT_COD") AS comune_istat_cod,
  normalize_string("COMUNE_CATASTO_COD") AS comune_catasto_cod,
  cast_int("ANNO_INIZIO") AS anno_inizio,
  cast_int("ANNO_FINE") AS anno_fine,
  cast_int("PROVINCIA_ISTAT_COD") AS provincia_istat_cod,
  cast_int("REGIONE_ISTAT_COD") AS regione_istat_cod,
  normalize_string("DENOMINAZIONE_PROV") AS denominazione_prov,
  CASE
    WHEN normalize_string("USERNAME") LIKE 'ZZ999%' THEN 'aggregato'
    ELSE 'ente_area_vasta'
  END AS livello_ente
FROM raw_input
WHERE normalize_string("USERNAME") IS NOT NULL
