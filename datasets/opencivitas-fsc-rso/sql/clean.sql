-- clean.sql — FSC multi-anno: pivot EAV→wide + join geografico.
-- Colonne raw sempre per posizione (col0=USERNAME, col1=nome componente, col2=valore).
--
-- Il pivot espone TUTTE le 32 componenti presenti nel RAW 2017-2026 (non solo le 6
-- storiche). Componenti non presenti in un anno restano NULL: vedi note/README.
-- FABBISOGNO_STANDARD: 100% valorizzato sui comuni 2017-2026 (verificato).

WITH parsed AS (
  SELECT
    normalize_string("column00") AS username,
    normalize_string("column01") AS componente,
    normalize_italian_number("column02") AS valore_num
  FROM raw_input
  WHERE normalize_string("column00") IS NOT NULL
    AND normalize_string("column01") IS NOT NULL
),
fsc AS (
  SELECT
    username,
    -- Popolazione e aggregati principali
    MAX(CASE WHEN componente = 'POPOLAZIONE' THEN valore_num END) AS popolazione,
    MAX(CASE WHEN componente = 'CAPACITA_FISCALE' THEN valore_num END) AS capacita_fiscale,
    MAX(CASE WHEN componente = 'FONDO_PEREQUATIVO' THEN valore_num END) AS fondo_perequativo,
    MAX(CASE WHEN componente = 'DOTAZIONE_FINALE_FSC' THEN valore_num END) AS dotazione_finale_fsc,
    MAX(CASE WHEN componente = 'DOTAZIONE_NETTA_FSC' THEN valore_num END) AS dotazione_netta_fsc,
    MAX(CASE WHEN componente = 'IMU_TASI_STANDARD' THEN valore_num END) AS imu_tasi_standard,
    MAX(CASE WHEN componente = 'TOTALE_RISORSE_STORICHE' THEN valore_num END) AS totale_risorse_storiche,
    -- Fabbisogni e componenti di calcolo
    MAX(CASE WHEN componente = 'FABBISOGNO_STANDARD' THEN valore_num END) AS fabbisogno_standard,
    MAX(CASE WHEN componente = 'FONDO_FSC_STANDARD' THEN valore_num END) AS fondo_fsc_standard,
    MAX(CASE WHEN componente = 'FONDO_FSC_STORICO' THEN valore_num END) AS fondo_fsc_storico,
    MAX(CASE WHEN componente = 'FONDO_STORICO' THEN valore_num END) AS fondo_storico,
    MAX(CASE WHEN componente = 'PERCENTUALE_STANDARD' THEN valore_num END) AS percentuale_standard,
    MAX(CASE WHEN componente = 'QUOTA_DI_ALIMENTAZIONE' THEN valore_num END) AS quota_di_alimentazione,
    -- Altre voci FSC
    MAX(CASE WHEN componente = 'ACCANTONAMENTO_FINALE' THEN valore_num END) AS accantonamento_finale,
    MAX(CASE WHEN componente = 'CONTRIBUTO_PICCOLI_COMUNI' THEN valore_num END) AS contributo_piccoli_comuni,
    MAX(CASE WHEN componente = 'CORRETTIVO_449DBIS' THEN valore_num END) AS correttivo_449dbis,
    MAX(CASE WHEN componente = 'CORRETTIVO_450' THEN valore_num END) AS correttivo_450,
    MAX(CASE WHEN componente = 'EFFETTO_PEREQUAZIONE' THEN valore_num END) AS effetto_perequazione,
    MAX(CASE WHEN componente = 'IMU_STANDARD' THEN valore_num END) AS imu_standard,
    MAX(CASE WHEN componente = 'TASI_STANDARD' THEN valore_num END) AS tasi_standard,
    MAX(CASE WHEN componente = 'RISTORO_IMU_TASI' THEN valore_num END) AS ristoro_imu_tasi,
    MAX(CASE WHEN componente = 'TOTALE_RIDUZIONI_RETTIFICHE' THEN valore_num END) AS totale_riduzioni_rettifiche,
    -- Risorse aggiuntive / obiettivi di servizio
    MAX(CASE WHEN componente = 'RISORSE_AGGIUNTIVE' THEN valore_num END) AS risorse_aggiuntive,
    MAX(CASE WHEN componente = 'RISORSE_ASILI_NIDO' THEN valore_num END) AS risorse_asili_nido,
    MAX(CASE WHEN componente = 'RISORSE_ASILI_NIDO_FELS' THEN valore_num END) AS risorse_asili_nido_fels,
    MAX(CASE WHEN componente = 'RISORSE_SERVIZI_SOCIALI' THEN valore_num END) AS risorse_servizi_sociali,
    MAX(CASE WHEN componente = 'RISORSE_SERVIZI_SOCIALI_FELS' THEN valore_num END) AS risorse_servizi_sociali_fels,
    MAX(CASE WHEN componente = 'RISORSE_TRASPORTO_STUD_DISABILI' THEN valore_num END) AS risorse_trasporto_stud_disabili,
    MAX(CASE WHEN componente = 'RISORSE_TRASP_STUD_DISABILI_FELS' THEN valore_num END) AS risorse_trasp_stud_disabili_fels,
    MAX(CASE WHEN componente = 'RISORSE_STORICHE_DI_RIFERIMENTO' THEN valore_num END) AS risorse_storiche_di_riferimento,
    -- Variazioni annuali (presenti solo 2017-2021)
    MAX(CASE WHEN componente = 'VARIAZIONE_ANNUALE_FSC' THEN valore_num END) AS variazione_annuale_fsc,
    MAX(CASE WHEN componente = 'VARIAZIONE_ANNUALE_FSC_PERC' THEN valore_num END) AS variazione_annuale_fsc_perc
  FROM parsed
  WHERE componente IN (
    'ACCANTONAMENTO_FINALE', 'CAPACITA_FISCALE', 'CONTRIBUTO_PICCOLI_COMUNI',
    'CORRETTIVO_449DBIS', 'CORRETTIVO_450', 'DOTAZIONE_FINALE_FSC',
    'DOTAZIONE_NETTA_FSC', 'EFFETTO_PEREQUAZIONE', 'FABBISOGNO_STANDARD',
    'FONDO_FSC_STANDARD', 'FONDO_FSC_STORICO', 'FONDO_PEREQUATIVO',
    'FONDO_STORICO', 'IMU_STANDARD', 'IMU_TASI_STANDARD',
    'PERCENTUALE_STANDARD', 'POPOLAZIONE', 'QUOTA_DI_ALIMENTAZIONE',
    'RISORSE_AGGIUNTIVE', 'RISORSE_ASILI_NIDO', 'RISORSE_ASILI_NIDO_FELS',
    'RISORSE_SERVIZI_SOCIALI', 'RISORSE_SERVIZI_SOCIALI_FELS',
    'RISORSE_STORICHE_DI_RIFERIMENTO', 'RISORSE_TRASPORTO_STUD_DISABILI',
    'RISORSE_TRASP_STUD_DISABILI_FELS', 'RISTORO_IMU_TASI', 'TASI_STANDARD',
    'TOTALE_RIDUZIONI_RETTIFICHE', 'TOTALE_RISORSE_STORICHE',
    'VARIAZIONE_ANNUALE_FSC', 'VARIAZIONE_ANNUALE_FSC_PERC'
  )
  GROUP BY username
),
enti AS (
  SELECT *
  FROM read_parquet('{support.opencivitas_fsc_enti_rso.mart}')
)
SELECT
  {year} AS anno,
  fsc.username,
  enti.denominazione AS comune,
  enti.provincia,
  enti.regione,
  enti.regione_istat_cod,
  enti.codice_istat,
  enti.codice_catastale,
  enti.sigla_provincia,
  COALESCE(enti.join_comuni_master_ok, FALSE) AS join_comuni_master_ok,
  fsc.popolazione,
  fsc.capacita_fiscale,
  fsc.fondo_perequativo,
  fsc.dotazione_finale_fsc,
  fsc.imu_tasi_standard,
  fsc.totale_risorse_storiche,
  -- Tutte le altre componenti FSC del RAW
  fsc.dotazione_netta_fsc,
  fsc.fabbisogno_standard,
  fsc.fondo_fsc_standard,
  fsc.fondo_fsc_storico,
  fsc.fondo_storico,
  fsc.percentuale_standard,
  fsc.quota_di_alimentazione,
  fsc.accantonamento_finale,
  fsc.contributo_piccoli_comuni,
  fsc.correttivo_449dbis,
  fsc.correttivo_450,
  fsc.effetto_perequazione,
  fsc.imu_standard,
  fsc.tasi_standard,
  fsc.ristoro_imu_tasi,
  fsc.totale_riduzioni_rettifiche,
  fsc.risorse_aggiuntive,
  fsc.risorse_asili_nido,
  fsc.risorse_asili_nido_fels,
  fsc.risorse_servizi_sociali,
  fsc.risorse_servizi_sociali_fels,
  fsc.risorse_trasporto_stud_disabili,
  fsc.risorse_trasp_stud_disabili_fels,
  fsc.risorse_storiche_di_riferimento,
  fsc.variazione_annuale_fsc,
  fsc.variazione_annuale_fsc_perc,
  -- Livello territoriale: la fonte include righe aggregate (regioni, ITALIA)
  -- mescolate ai comuni. Le marchiamo per non sommarle per errore.
  CASE
    WHEN fsc.username LIKE 'ZZ999ITA%' THEN 'nazionale'
    WHEN fsc.username LIKE 'ZZ999REG%' THEN 'regione'
    WHEN fsc.username LIKE 'ZZ999%' THEN 'altro'
    ELSE 'comune'
  END AS livello_territoriale,
  enti.username IS NOT NULL AS join_enti_ok
FROM fsc
-- LEFT JOIN: i comuni assenti dall'anagrafica (fusioni/abolizioni) non vengono
-- scartati; restano con geografia NULL e join_enti_ok = false. L'anagrafica è
-- single-year 2025: il recupero completo richiede un'anagrafica multi-anno.
LEFT JOIN enti ON fsc.username = enti.username
WHERE fsc.username IS NOT NULL
ORDER BY enti.regione, enti.provincia, enti.denominazione
