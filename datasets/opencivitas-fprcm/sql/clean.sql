-- clean.sql — FPRCM multi-anno: pivot EAV→wide + join geografico.
-- Colonne raw sempre per posizione (col0=USERNAME, col1=nome componente, col2=valore).
-- Espone TUTTE le 19 componenti presenti nel RAW 2022-2026.
-- Gli username ZZ999TIP* (aggregati CITTA' METROPOLITANE / PROVINCE) sono
-- conservati nel clean con livello_ente='aggregato' e filtrati nei MART ente.

WITH parsed AS (
  SELECT
    normalize_string("column00") AS username,
    normalize_string("column01") AS componente,
    normalize_italian_number("column02") AS valore_num
  FROM raw_input
  WHERE normalize_string("column00") IS NOT NULL
    AND normalize_string("column01") IS NOT NULL
),
fprcm AS (
  SELECT
    username,
    MAX(CASE WHEN componente = 'POPOLAZIONE' THEN valore_num END) AS popolazione,
    MAX(CASE WHEN componente = 'CAPACITA_FISCALI' THEN valore_num END) AS capacita_fiscale,
    MAX(CASE WHEN componente = 'FABBISOGNI_STANDARD' THEN valore_num END) AS fabbisogni_standard,
    MAX(CASE WHEN componente = 'CONTRIBUTO_FONDAMENTALI_PROV' THEN valore_num END) AS contributo_fondamentali_prov,
    MAX(CASE WHEN componente = 'TOTALE_CONTR_FONDI_CORR_2021' THEN valore_num END) AS totale_contributi_fondi_correnti,
    MAX(CASE WHEN componente = 'COMPENSAZIONE_IPT' THEN valore_num END) AS compensazione_ipt,
    MAX(CASE WHEN componente = 'CONCORSO_COMMA_418' THEN valore_num END) AS concorso_comma_418,
    MAX(CASE WHEN componente = 'CONCORSO_FINPUBBL_2021' THEN valore_num END) AS concorso_finpubbl_2021,
    MAX(CASE WHEN componente = 'CONCORSO_NETTO_FINPUBBL_2021' THEN valore_num END) AS concorso_netto_finpubbl_2021,
    MAX(CASE WHEN componente = 'CONCORSO_NETTO_FINPUBBL_RESID' THEN valore_num END) AS concorso_netto_finpubbl_resid,
    MAX(CASE WHEN componente = 'CONCORSO_NETTO_FINPUBBL_RIASSEGN' THEN valore_num END) AS concorso_netto_finpubbl_riassegn,
    MAX(CASE WHEN componente = 'CONCORSO_NETTO_FINPUBBL_STANDARD' THEN valore_num END) AS concorso_netto_finpubbl_standard,
    MAX(CASE WHEN componente = 'CONCORSO_NETTO_FINPUBBL_STORICO' THEN valore_num END) AS concorso_netto_finpubbl_storico,
    MAX(CASE WHEN componente = 'CONTRIBUTO_COMMA_439' THEN valore_num END) AS contributo_comma_439,
    MAX(CASE WHEN componente = 'CONTRIBUTO_COMMA_754' THEN valore_num END) AS contributo_comma_754,
    MAX(CASE WHEN componente = 'CONTRIBUTO_COMMA_838' THEN valore_num END) AS contributo_comma_838,
    MAX(CASE WHEN componente = 'FONDO_SPER_RIEQUILIBRIO_2018' THEN valore_num END) AS fondo_sper_riequilibrio_2018,
    MAX(CASE WHEN componente = 'RIDUZIONE_69MILIONI' THEN valore_num END) AS riduzione_69milioni,
    MAX(CASE WHEN componente = 'RISORSE_AGGIUNTIVE' THEN valore_num END) AS risorse_aggiuntive
  FROM parsed
  WHERE componente IN (
    'POPOLAZIONE', 'CAPACITA_FISCALI', 'FABBISOGNI_STANDARD',
    'CONTRIBUTO_FONDAMENTALI_PROV', 'TOTALE_CONTR_FONDI_CORR_2021',
    'COMPENSAZIONE_IPT', 'CONCORSO_COMMA_418', 'CONCORSO_FINPUBBL_2021',
    'CONCORSO_NETTO_FINPUBBL_2021', 'CONCORSO_NETTO_FINPUBBL_RESID',
    'CONCORSO_NETTO_FINPUBBL_RIASSEGN', 'CONCORSO_NETTO_FINPUBBL_STANDARD',
    'CONCORSO_NETTO_FINPUBBL_STORICO', 'CONTRIBUTO_COMMA_439',
    'CONTRIBUTO_COMMA_754', 'CONTRIBUTO_COMMA_838',
    'FONDO_SPER_RIEQUILIBRIO_2018', 'RIDUZIONE_69MILIONI',
    'RISORSE_AGGIUNTIVE'
  )
  GROUP BY username
),
enti AS (
  SELECT *
  FROM read_parquet('{support.opencivitas_fprcm_enti.mart}')
)
SELECT
  {year} AS anno,
  fprcm.username,
  enti.denominazione AS ente,
  enti.tipologia_ente,
  enti.livello_ente,
  enti.provincia,
  enti.regione,
  enti.provincia_istat_cod,
  enti.regione_istat_cod,
  fprcm.popolazione,
  fprcm.capacita_fiscale,
  fprcm.fabbisogni_standard,
  fprcm.contributo_fondamentali_prov,
  fprcm.totale_contributi_fondi_correnti,
  fprcm.compensazione_ipt,
  fprcm.concorso_comma_418,
  fprcm.concorso_finpubbl_2021,
  fprcm.concorso_netto_finpubbl_2021,
  fprcm.concorso_netto_finpubbl_resid,
  fprcm.concorso_netto_finpubbl_riassegn,
  fprcm.concorso_netto_finpubbl_standard,
  fprcm.concorso_netto_finpubbl_storico,
  fprcm.contributo_comma_439,
  fprcm.contributo_comma_754,
  fprcm.contributo_comma_838,
  fprcm.fondo_sper_riequilibrio_2018,
  fprcm.riduzione_69milioni,
  fprcm.risorse_aggiuntive,
  enti.username IS NOT NULL AS join_enti_ok
FROM fprcm
INNER JOIN enti ON fprcm.username = enti.username
WHERE fprcm.username IS NOT NULL
ORDER BY enti.regione, enti.provincia, enti.denominazione
