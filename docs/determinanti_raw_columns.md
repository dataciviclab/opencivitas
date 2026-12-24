# Determinanti — variabili RAW esposte nel CLEAN

Il CLEAN espone tutte le variabili del RAW (eccetto `usr`, usato per `username_fonte`, e `USERNAME`, duplicato di `usr`).
Nomi clean: quelli storici per le 26 variabili già mappate, nome raw in minuscolo per le altre, `*_fonte` per i metadati di fonte.
Colonne assenti in un anno = NULL. Anni di disponibilità verificati sul RAW locale (2017, 2018, 2019, 2021, 2022, 2023).

| RAW | CLEAN | Tipo | Anni con colonna nel RAW |
|---|---|---|---|
| `ANNO_FINE` | `anno_fine` | INTEGER | 2022, 2023 |
| `ANNO_INIZIO` | `anno_inizio` | INTEGER | 2022, 2023 |
| `CODICE_MINISTERO_INTERNO` | `codice_ministero_interno` | BIGINT | 2022, 2023 |
| `COMUNE_CATASTO_COD` | `comune_catasto_cod_fonte` | VARCHAR | 2022, 2023 |
| `COMUNE_ISTAT_COD` | `comune_istat_cod_fonte` | VARCHAR | 2022, 2023 |
| `COORD_OUT` | `coord_servizi` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `COORD_SPESA` | `coord_spesa` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `COSTO_LAVORO_PROAB` | `costo_lavoro_procapite` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `D03` | `d03` | DOUBLE | 2022, 2023 |
| `DESCR_NON_VALUTABILE_OUT_TOT` | `descr_non_valutabile_out_tot` | VARCHAR | 2017, 2018, 2021, 2022, 2023 |
| `DESCR_NON_VALUTABILE_SPESA_TOT` | `descr_non_valutabile_spesa_tot` | VARCHAR | 2017, 2018, 2021, 2022, 2023 |
| `DIFF_OUT_PERC_TOT` | `diff_servizi_pct` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `DIPENDENTI_X1000AB` | `dipendenti_x1000ab` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `ENTE` | `ente_fonte` | VARCHAR | 2022, 2023 |
| `FL_DIF_OUTPUT_MAG_0` | `fl_dif_output_mag_0` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_DIF_OUTPUT_MIN_0` | `fl_dif_output_min_0` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_DIF_SPESA_MAG_0` | `fl_dif_spesa_mag_0` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_DIF_SPESA_MIN_0` | `fl_dif_spesa_min_0` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_NO_CONFRONTO_OUT` | `fl_no_confronto_out` | DOUBLE | 2019, 2021, 2022, 2023 |
| `FL_NO_CONFRONTO_SPESA` | `fl_no_confronto_spesa` | DOUBLE | 2019, 2021, 2022, 2023 |
| `FL_NO_VALUTABILE` | `flag_non_valutabile` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_SPESA_MENO_OUT_MENO` | `flag_spesa_giu_servizi_giu` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_SPESA_MENO_OUT_PIU` | `flag_spesa_giu_servizi_su` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_SPESA_PIU_OUT_MENO` | `flag_spesa_su_servizi_giu` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FL_SPESA_PIU_OUT_PIU` | `flag_spesa_su_servizi_su` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FST_RIPROPORZIONATO_BI` | `spesa_standard` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `FST_RIPROPORZIONATO_BI_PROAB` | `spesa_standard_procapite` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_A00501_P` | `f_a00501_p` | DOUBLE | 2017, 2018, 2019 |
| `F_A01001_P` | `f_a01001_p` | DOUBLE | 2017, 2018, 2019 |
| `F_ABIT_DISP_MEAN_C` | `f_abit_disp_mean_c` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_ABIT_LOC_E_ALTRI_UTIL_MEAN_C` | `f_abit_loc_e_altri_util_mean_c` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_ADDETTI_R_I_2016_N_P` | `f_addetti_r_i_2016_n_p` | DOUBLE | 2017 |
| `F_ADDETTI_R_I_2018_N_P` | `f_addetti_r_i_2018_n_p` | DOUBLE | 2018 |
| `F_ADDETTI_R_I_2019_N_P` | `f_addetti_r_i_2019_n_p` | DOUBLE | 2019 |
| `F_ALUNNI_HANDICAP_MEAN` | `f_alunni_handicap_mean` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_ASILO_NIDO` | `f_asilo_nido` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_CONTESTO` | `det_fattore_contesto` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_COSTO_LAV_SCOST_AMM` | `f_costo_lav_scost_amm` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_COSTO_LAV_SCOST_IST` | `f_costo_lav_scost_ist` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_COSTO_LAV_SCOST_POL` | `f_costo_lav_scost_pol` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_COSTO_LAV_SCOST_TERR` | `f_costo_lav_scost_terr` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_COSTO_LAV_SCOST_VIAB` | `f_costo_lav_scost_viab` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DENSITA_MEAN` | `det_densita` | DOUBLE | 2021, 2022, 2023 |
| `F_DEPRIVAZIONE_MEAN` | `det_deprivazione` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DIFFERENZIATA` | `f_differenziata` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DIFF_PENDOLARI_N_P` | `det_pendolari` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DISECONOMIA_SCALA` | `f_diseconomia_scala` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DISTANZA` | `f_distanza` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_DUMMY_ARMATO` | `f_dummy_armato` | DOUBLE | 2021, 2022, 2023 |
| `F_DUMMY_M76` | `f_dummy_m76` | DOUBLE | 2017, 2018, 2019 |
| `F_DUMMY_M77` | `f_dummy_m77` | DOUBLE | 2017, 2018, 2019 |
| `F_DUMMY_STRUTTURE` | `f_dummy_strutture` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_FASCIA_SON` | `f_fascia_son` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_GESTIONE` | `f_gestione` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_IMMOBILI_TOTALI_ALL_CAT_N_P` | `f_immobili_totali_all_cat_n_p` | DOUBLE | 2017, 2018, 2019 |
| `F_IMMOBILI_TOTALI_P` | `det_immobili` | DOUBLE | 2021, 2022, 2023 |
| `F_INCID_15_64_MEAN` | `det_pop_15_64` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INCID_65_74_MEAN` | `det_pop_65_74` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INCID_OLTRE_75_MEAN` | `det_ultra_75` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INCID_POP_STRA_MEAN` | `det_pop_straniera` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_IND_INCIDENZA_POP_ANZ` | `f_ind_incidenza_pop_anz` | DOUBLE | 2017, 2018, 2019 |
| `F_INFRASTRUTTURE` | `f_infrastrutture` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INTERCEPT_IMM_VET` | `f_intercept_imm_vet` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INTERCEPT_POP_3_14` | `f_intercept_pop_3_14` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_INTERCEPT_TONN_RIF` | `f_intercept_tonn_rif` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_ISTAT_COMUNE_LITORANEO_SN` | `f_istat_comune_litoraneo_sn` | DOUBLE | 2017, 2018, 2019 |
| `F_ISTAT_DENS_2017_KMQ` | `f_istat_dens_2017_kmq` | DOUBLE | 2017 |
| `F_ISTAT_DENS_2018_KMQ` | `f_istat_dens_2018_kmq` | DOUBLE | 2018 |
| `F_ISTAT_DENS_2019_KMQ` | `f_istat_dens_2019_kmq` | DOUBLE | 2019 |
| `F_ISTAT_GENER_STRADE_INTER_KM_P` | `f_istat_gener_strade_inter_km_p` | DOUBLE | 2017, 2018, 2019 |
| `F_ISTAT_GENER_STRADE_KM_MEAN` | `f_istat_gener_strade_km_mean` | DOUBLE | 2021, 2022, 2023 |
| `F_ISTAT_SUPERF_TOTALE_KMQ_P` | `f_istat_superf_totale_kmq_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_ISTAT_VISITATORI_MUSEI_P` | `f_istat_visitatori_musei_p` | DOUBLE | 2017, 2018, 2019 |
| `F_M85_TOT_P` | `f_m85_tot_p` | DOUBLE | 2017, 2018, 2019 |
| `F_M89_TOT_P` | `f_m89_tot_p` | DOUBLE | 2017, 2018, 2019 |
| `F_MERCATI_P_MEAN` | `f_mercati_p_mean` | DOUBLE | 2021, 2022, 2023 |
| `F_M_AL_COMUNALI_P` | `f_m_al_comunali_p` | DOUBLE | 2017, 2018 |
| `F_M_AL_COMUNALI_P_MEAN` | `f_m_al_comunali_p_mean` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_M_AL_DISABILI_COMU_P` | `f_m_al_disabili_comu_p` | DOUBLE | 2017, 2018 |
| `F_M_AL_DISABILI_COMU_P_MEAN` | `f_m_al_disabili_comu_p_mean` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_M_AL_PRIVATE_P` | `f_m_al_private_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_M_INCIDENTI_P` | `f_m_incidenti_p` | DOUBLE | 2021, 2022, 2023 |
| `F_M_PASTI_TOT_P_MEAN` | `f_m_pasti_tot_p_mean` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_M_PREPOST_ESTIVI_P` | `f_m_prepost_estivi_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_M_QUERELE_P` | `f_m_querele_p` | DOUBLE | 2021, 2022, 2023 |
| `F_M_REFEZIONE_P` | `f_m_refezione_p` | DOUBLE | 2017, 2018 |
| `F_M_SCUOLE_STAT_COM_N_P` | `f_m_scuole_stat_com_n_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_M_SPAZI_TOT_P` | `f_m_spazi_tot_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_M_TRASPORTO_DISABILI_P` | `f_m_trasporto_disabili_p` | DOUBLE | 2017, 2018 |
| `F_M_TRASPORTO_UTENTI_P` | `f_m_trasporto_utenti_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_M_TRASP_DISABILI_P_MEAN` | `f_m_trasp_disabili_p_mean` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_OMI_AFFITTO_MQ_2017_EURO_SCOST` | `f_omi_affitto_mq_2017_euro_scost` | DOUBLE | 2017 |
| `F_OMI_AFFITTO_MQ_2018_EURO_SCOST` | `f_omi_affitto_mq_2018_euro_scost` | DOUBLE | 2018 |
| `F_OMI_AFFITTO_MQ_2019_EURO_SCOST` | `f_omi_affitto_mq_2019_euro_scost` | DOUBLE | 2019 |
| `F_OUTPUT_ALTRI_ESOGENI_P` | `f_output_altri_esogeni_p` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_OUTPUT_ST_CON_P_LUCE_C` | `f_output_st_con_p_luce_c` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_P4_P3_Q` | `f_p4_p3_q` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_POP_C` | `det_popolazione` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_POP_SPLINE_60000` | `f_pop_spline_60000` | DOUBLE | 2017, 2018, 2019 |
| `F_PRESENZE_COMUNE_2017_P` | `f_presenze_comune_2017_p` | DOUBLE | 2017 |
| `F_PRESENZE_COMUNE_2018_P` | `f_presenze_comune_2018_p` | DOUBLE | 2018 |
| `F_PRESENZE_COMUNE_2019_P` | `f_presenze_comune_2019_p` | DOUBLE | 2019 |
| `F_PRESENZE_COMUNE_MEAN` | `f_presenze_comune_mean` | DOUBLE | 2021, 2022, 2023 |
| `F_PREZZO_INFORMATICO_SCOST` | `f_prezzo_informatico_scost` | DOUBLE | 2017, 2018, 2019 |
| `F_PREZZO_VEIC_FINALE_POL_SCOST` | `f_prezzo_veic_finale_pol_scost` | DOUBLE | 2021, 2022, 2023 |
| `F_PREZZO_VEIC_FIN_POLIZIA_SCOST` | `f_prezzo_veic_fin_polizia_scost` | DOUBLE | 2017, 2018, 2019 |
| `F_QUOTA_CLTP_PRIMSEC1` | `f_quota_cltp_primsec1` | DOUBLE | 2019, 2021, 2022, 2023 |
| `F_QUOTA_CLTP_SU_CLTO_SEC1` | `f_quota_cltp_su_clto_sec1` | DOUBLE | 2017, 2018 |
| `F_QUOTA_CL_40_SU_CL_PRIM` | `f_quota_cl_40_su_cl_prim` | DOUBLE | 2017, 2018 |
| `F_RETRIBUZIONI_2017_EURO_SCOST` | `f_retribuzioni_2017_euro_scost` | DOUBLE | 2017 |
| `F_RETRIBUZIONI_2018_EURO_SCOST` | `f_retribuzioni_2018_euro_scost` | DOUBLE | 2018 |
| `F_SCUOLE_P` | `f_scuole_p` | DOUBLE | 2017, 2018, 2019 |
| `F_SISMICO_RISCHIO_ALTO` | `f_sismico_rischio_alto` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_STALLI_P_MEAN` | `f_stalli_p_mean` | DOUBLE | 2021, 2022, 2023 |
| `F_TIPRACCOLTA` | `f_tipraccolta` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_VALORE_BENCHMARK_ORE` | `f_valore_benchmark_ore` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `F_VALORE_BENCHMARK_UT` | `f_valore_benchmark_ut` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `POSIZIONE_OUTPUT_PERC_TOT` | `livello_servizi` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `POSIZIONE_SPESA_PERC_TOT` | `livello_spesa` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `PROVINCIA_DES` | `provincia_fonte_des` | VARCHAR | 2022, 2023 |
| `PROVINCIA_ISTAT_COD` | `provincia_istat_cod_fonte` | DOUBLE | 2022, 2023 |
| `REGIONE_DES` | `regione_fonte_des` | VARCHAR | 2022, 2023 |
| `REGIONE_ISTAT_COD` | `regione_istat_cod_fonte` | DOUBLE | 2022, 2023 |
| `SERV_NO_VALUT_OUT_TOT` | `serv_no_valut_out_tot` | VARCHAR | 2017, 2018, 2019, 2021, 2022, 2023 |
| `SERV_NO_VALUT_SPESA_TOT` | `serv_no_valut_spesa_tot` | VARCHAR | 2017, 2018, 2019, 2021, 2022, 2023 |
| `SPESA_STORICA` | `spesa_storica` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `SPESA_STORICA_PROAB` | `spesa_storica_procapite` | DOUBLE | 2017, 2018, 2019, 2021, 2022, 2023 |
| `T21` | `t21` | DOUBLE | 2017, 2018, 2019, 2021 |
| `TIPOLOGIA_ENTE` | `tipologia_ente_fonte` | VARCHAR | 2022, 2023 |

Nota: `F_DENSITA_MEAN` e `F_IMMOBILI_TOTALI_P` esistono come colonna anche nel 2017–2019, ma i valori sono interamente vuoti; i valori non nulli partono dal 2021.
