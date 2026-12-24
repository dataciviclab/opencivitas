-- mart_compose.sql — base ente FPRCM: tutte le componenti + metriche pro-capite.
--
-- Il pivot e il join geografico sono già stati fatti nel CLEAN.
-- Gli aggregati ZZ999TIP* restano nel clean con livello_ente='aggregato' ma non
-- entrano nel mart (solo enti di area vasta).

select
  anno,
  username,
  ente, tipologia_ente, provincia, regione, provincia_istat_cod, regione_istat_cod,
  popolazione,
  capacita_fiscale,
  fabbisogni_standard,
  contributo_fondamentali_prov,
  totale_contributi_fondi_correnti,
  compensazione_ipt,
  concorso_comma_418,
  concorso_finpubbl_2021,
  concorso_netto_finpubbl_2021,
  concorso_netto_finpubbl_resid,
  concorso_netto_finpubbl_riassegn,
  concorso_netto_finpubbl_standard,
  concorso_netto_finpubbl_storico,
  contributo_comma_439,
  contributo_comma_754,
  contributo_comma_838,
  fondo_sper_riequilibrio_2018,
  riduzione_69milioni,
  risorse_aggiuntive,
  join_enti_ok,
  case
    when popolazione is not null and popolazione <> 0
      then capacita_fiscale / popolazione
    else null
  end as capacita_fiscale_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then fabbisogni_standard / popolazione
    else null
  end as fabbisogni_standard_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then contributo_fondamentali_prov / popolazione
    else null
  end as contributo_fondamentali_procapite,
  case
    when popolazione is not null and popolazione <> 0
      then totale_contributi_fondi_correnti / popolazione
    else null
  end as totale_contributi_fondi_correnti_procapite
from clean_input
where livello_ente = 'ente_area_vasta'
order by regione, provincia, ente
