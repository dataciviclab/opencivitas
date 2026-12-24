-- mart_comuni.sql — Base comunale indicatori: valori, geografia e popolazione.
--
-- Una riga per comune × anno con:
--   - 15 indicatori pivottati da EAV a wide (14 core + servizi sociali)
--   - geografia da anagrafica 2025 + codice ISTAT nullable (comuni_master)
--   - popolazione FSC con provenienza esplicita
--   - fascia popolazione e conteggio indicatori presenti
-- I benchmark (media, mediana, percentili, delta) stanno in mart_benchmark_comuni.

WITH pivotted AS (
    SELECT
        username,
        anno,
        -- Performance: rifiuti
        MAX(CASE WHEN indicatore LIKE 'RACC_DIFFER_PERC%' THEN valore_num END) AS raccolta_differenziata_pct,
        MAX(CASE WHEN indicatore LIKE 'RIFIUTI_URBANI%P_KG%' THEN valore_num END) AS rifiuti_kg_proab,
        -- Performance: istruzione
        MAX(CASE WHEN indicatore LIKE 'M_REFEZIONE_PERC%' THEN valore_num END) AS mensa_scolastica_pct,
        MAX(CASE WHEN indicatore LIKE 'M_SPAZI_TOT_P%' THEN valore_num END) AS mq_scuole_per_ab,
        MAX(CASE WHEN indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%' THEN valore_num END) AS trasporti_scuola_pct,
        -- Performance: sociale / nido
        MAX(CASE WHEN indicatore LIKE 'SUPERF_TOT_C%' THEN valore_num END) AS nido_mq_per_utente,
        MAX(CASE WHEN indicatore = 'PERC_COPERTURA_SOC' THEN valore_num END) AS servizi_sociali_pct,
        -- Performance: viabilita
        MAX(CASE WHEN indicatore LIKE 'ISTAT_GENER_STRADE_INTER_KM%' THEN valore_num END) AS strade_interne_km,
        -- Performance: polizia locale
        MAX(CASE WHEN indicatore LIKE 'INCIDENTI_PM%' THEN valore_num END) AS incidenti_per1000ab,
        -- Performance: amministrazione
        MAX(CASE WHEN indicatore LIKE 'DIPENDENTI_X1000AB%' AND ambito = 'amministrazione' THEN valore_num END) AS dipendenti_per1000ab,
        -- Contesto
        MAX(CASE WHEN indicatore LIKE 'REDDITO_MEAN%' THEN valore_num END) AS reddito_medio,
        MAX(CASE WHEN indicatore LIKE 'INCID_POP_STRA_MEAN%' THEN valore_num END) AS pop_straniera_pct,
        MAX(CASE WHEN indicatore LIKE 'INCID_OLTRE_75_MEAN%' THEN valore_num END) AS ultra75enni_pct,
        MAX(CASE WHEN indicatore LIKE 'IND_POP02_SU_POPTOT_PCT%' THEN valore_num END) AS bambini0_2_pct,
        MAX(CASE WHEN indicatore LIKE 'INCIDENZA_POP_3_14_PERC%' THEN valore_num END) AS pop_3_14_pct
    FROM clean_input
    -- Solo comuni: le righe aggregate (regioni, ITALIA, aree) restano nel clean.
    WHERE tipo_indicatore = 'IND'
      AND valore_num IS NOT NULL
      AND livello_territoriale = 'comune'
    GROUP BY username, anno
),
with_geo AS (
    SELECT
        p.*,
        e.denominazione AS comune,
        e.provincia,
        e.regione,
        e.regione_istat_cod,
        e.codice_istat,
        e.codice_catastale,
        e.sigla_provincia,
        COALESCE(e.join_comuni_master_ok, FALSE) AS join_comuni_master_ok,
        f.popolazione,
        CASE WHEN f.popolazione IS NOT NULL THEN 'fsc' END AS popolazione_fonte,
        e.username IS NOT NULL AS join_enti_ok,
        CASE
            WHEN f.popolazione IS NULL THEN 'N/D'
            WHEN f.popolazione < 1000 THEN '01_micro <1k'
            WHEN f.popolazione < 5000 THEN '02_piccolo 1-5k'
            WHEN f.popolazione < 15000 THEN '03_medio 5-15k'
            WHEN f.popolazione < 50000 THEN '04_grande 15-50k'
            ELSE '05_metro 50k+'
        END AS fascia_popolazione,
        (
            (CASE WHEN p.raccolta_differenziata_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.rifiuti_kg_proab IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.mensa_scolastica_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.mq_scuole_per_ab IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.trasporti_scuola_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.nido_mq_per_utente IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.servizi_sociali_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.strade_interne_km IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.incidenti_per1000ab IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.dipendenti_per1000ab IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.reddito_medio IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.pop_straniera_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.ultra75enni_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.bambini0_2_pct IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN p.pop_3_14_pct IS NOT NULL THEN 1 ELSE 0 END)
        ) AS n_indicatori_presenti
    FROM pivotted p
    LEFT JOIN read_parquet('{support.opencivitas_fsc_enti_rso.mart}') e
        ON p.username = e.username
    LEFT JOIN read_parquet('{root}/data/mart/opencivitas_fsc_rso/*/mart_compose_comuni.parquet', union_by_name=true) f
        ON p.username = f.username AND p.anno = f.anno
)
SELECT *
FROM with_geo
ORDER BY regione, provincia, comune, anno
