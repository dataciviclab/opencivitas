-- mart_compose.sql — base comunale FSC: componenti complete + metriche pro-capite.
--
-- Il pivot e il join geografico sono già stati fatti nel CLEAN.
-- Qui aggiungiamo le metriche procapite derivate ed esponiamo tutte le
-- componenti FSC disponibili nel clean (con NULL dove la componente non esiste nell'anno).

select
  anno,
  case
    when anno = 2026 then '2026_roma_esclusa'
    when anno >= 2021 then '2021_2025_rifiuti_neutralizzati'
    else '2017_2020_pre_neutralizzazione'
  end as regime_metodo,
  case when anno >= 2021 then true else false end as neutralizzazione_rifiuti,
  case when anno = 2026 then true else false end as roma_esclusa,
  username,
  comune, provincia, regione, regione_istat_cod,
  codice_istat, codice_catastale, sigla_provincia, join_comuni_master_ok,
  popolazione,
  capacita_fiscale,
  fondo_perequativo,
  dotazione_finale_fsc,
  dotazione_netta_fsc,
  imu_tasi_standard,
  totale_risorse_storiche,
  fabbisogno_standard,
  fondo_fsc_standard,
  fondo_fsc_storico,
  fondo_storico,
  percentuale_standard,
  quota_di_alimentazione,
  accantonamento_finale,
  contributo_piccoli_comuni,
  correttivo_449dbis,
  correttivo_450,
  effetto_perequazione,
  imu_standard,
  tasi_standard,
  ristoro_imu_tasi,
  totale_riduzioni_rettifiche,
  risorse_aggiuntive,
  risorse_asili_nido,
  risorse_asili_nido_fels,
  risorse_servizi_sociali,
  risorse_servizi_sociali_fels,
  risorse_trasporto_stud_disabili,
  risorse_trasp_stud_disabili_fels,
  risorse_storiche_di_riferimento,
  variazione_annuale_fsc,
  variazione_annuale_fsc_perc,
  join_enti_ok,
  case
    when popolazione is not null and popolazione <> 0
      then capacita_fiscale / popolazione
    else null
  end as capacita_fiscale_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then fondo_perequativo / popolazione
    else null
  end as fondo_perequativo_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then dotazione_finale_fsc / popolazione
    else null
  end as dotazione_finale_fsc_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then fabbisogno_standard / popolazione
    else null
  end as fabbisogno_standard_procapite
from clean_input
-- Solo comuni: le righe aggregate (regioni, ITALIA) restano nel clean,
-- marcate da livello_territoriale.
where livello_territoriale = 'comune'
order by regione, provincia, comune
