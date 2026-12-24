-- mart_metadati.sql — glossario arricchito con unità, definizione e direzione.
--
-- La fonte XLSX non espone unità/definizione/direzione in colonne strutturate:
-- curatela esplicita per i 15 indicatori esposti in mart_comuni.
--
-- Backfill descrizioni mancanti: per le righe senza descrizione recuperiamo
-- l'ultima descrizione non nulla dello stesso (codice_indicatore, ambito) da un
-- anno precedente SOLO se tutte le descrizioni precedenti sono identiche
-- (nessun conflitto). Provenienza e stato sono tracciati in
-- descrizione_stato / descrizione_anno_fonte:
--   fonte     = descrizione presente nella fonte dell'anno
--   recuperata = descrizione univoca da un anno precedente
--   mancante  = assente senza recupero sicuro (conflitto o nessun anno prima)

WITH arricchito AS (
  SELECT
    *,
    CASE
      WHEN codice_indicatore LIKE 'RACC_DIFFER_PERC%' THEN '%'
      WHEN codice_indicatore LIKE 'RIFIUTI_URBANI%P_KG%' THEN 'kg/abitante'
      WHEN codice_indicatore LIKE 'M_REFEZIONE_PERC%' THEN '%'
      WHEN codice_indicatore = 'M_SPAZI_TOT_P' THEN 'mq per abitante 3-14 anni'
      WHEN codice_indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%' THEN '%'
      WHEN codice_indicatore = 'SUPERF_TOT_C' THEN 'mq per utente'
      WHEN codice_indicatore = 'PERC_COPERTURA_SOC' THEN '% residenti'
      WHEN codice_indicatore LIKE 'ISTAT_GENER_STRADE_INTER_KM%' THEN 'km'
      WHEN codice_indicatore LIKE 'INCIDENTI_PM%' THEN 'per 1.000 abitanti'
      WHEN codice_indicatore LIKE 'DIPENDENTI_X1000AB%' THEN 'per 1.000 abitanti'
      WHEN codice_indicatore LIKE 'REDDITO_MEAN%' THEN 'euro'
      WHEN codice_indicatore LIKE 'INCID_POP_STRA_MEAN%' THEN '%'
      WHEN codice_indicatore LIKE 'INCID_OLTRE_75_MEAN%' THEN '%'
      WHEN codice_indicatore LIKE 'IND_POP02_SU_POPTOT_PCT%' THEN '%'
      WHEN codice_indicatore LIKE 'INCIDENZA_POP_3_14_PERC%' THEN '%'
    END AS unita,
    CASE
      WHEN codice_indicatore LIKE 'RACC_DIFFER_PERC%'
        THEN 'Quota di rifiuti urbani raccolti in modo differenziato sul totale dei rifiuti urbani.'
      WHEN codice_indicatore LIKE 'RIFIUTI_URBANI%P_KG%'
        THEN 'Quantità di rifiuti urbani prodotti per abitante.'
      WHEN codice_indicatore LIKE 'M_REFEZIONE_PERC%'
        THEN 'Quota di utenti del servizio mensa scolastica sulla popolazione 3-14 anni (valori >100% nella fonte da verificare).'
      WHEN codice_indicatore = 'M_SPAZI_TOT_P'
        THEN 'Superficie dei plessi comunali e statali per abitante tra 3 e 14 anni.'
      WHEN codice_indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%'
        THEN 'Quota di utenti trasportati dal servizio istruzione sulla popolazione 3-14 anni (valori >100% nella fonte da verificare).'
      WHEN codice_indicatore = 'SUPERF_TOT_C'
        THEN 'Superficie esterna e interna adibita ad asilo nido per utente.'
      WHEN codice_indicatore = 'PERC_COPERTURA_SOC'
        THEN 'Quota di residenti utenti dei servizi sociali comunali, esclusi gli asili nido.'
      WHEN codice_indicatore LIKE 'ISTAT_GENER_STRADE_INTER_KM%'
        THEN 'Lunghezza delle strade del comune in km.'
      WHEN codice_indicatore LIKE 'INCIDENTI_PM%'
        THEN 'Incidenti stradali rilevati dalla polizia municipale per 1.000 abitanti.'
      WHEN codice_indicatore LIKE 'DIPENDENTI_X1000AB%'
        THEN 'Dipendenti comunali per 1.000 abitanti.'
      WHEN codice_indicatore LIKE 'REDDITO_MEAN%'
        THEN 'Reddito imponibile ai fini delle addizionali IRPEF (media pluriennale nella fonte).'
      WHEN codice_indicatore LIKE 'INCID_POP_STRA_MEAN%'
        THEN 'Quota di popolazione straniera residente (media triennale nella fonte).'
      WHEN codice_indicatore LIKE 'INCID_OLTRE_75_MEAN%'
        THEN 'Quota di popolazione residente con oltre 75 anni (media triennale nella fonte).'
      WHEN codice_indicatore LIKE 'IND_POP02_SU_POPTOT_PCT%'
        THEN 'Quota di popolazione residente tra 0 e 2 anni.'
      WHEN codice_indicatore LIKE 'INCIDENZA_POP_3_14_PERC%'
        THEN 'Quota di popolazione residente tra 3 e 14 anni.'
    END AS definizione,
    CASE
      WHEN codice_indicatore LIKE 'RACC_DIFFER_PERC%' THEN 'alta_migliore'
      WHEN codice_indicatore LIKE 'RIFIUTI_URBANI%P_KG%' THEN 'bassa_migliore'
      WHEN codice_indicatore LIKE 'INCIDENTI_PM%' THEN 'bassa_migliore'
      -- Copertura servizi scolastici: valori >100% nella fonte (da verificare),
      -- direzione neutra come PERC_COPERTURA_SOC.
      WHEN codice_indicatore LIKE 'M_REFEZIONE_PERC%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%' THEN 'contesto'
      WHEN codice_indicatore = 'M_SPAZI_TOT_P' THEN 'contesto'
      WHEN codice_indicatore = 'PERC_COPERTURA_SOC' THEN 'contesto'
      WHEN codice_indicatore = 'SUPERF_TOT_C' THEN 'contesto'
      WHEN codice_indicatore LIKE 'ISTAT_GENER_STRADE_INTER_KM%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'DIPENDENTI_X1000AB%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'REDDITO_MEAN%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'INCID_POP_STRA_MEAN%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'INCID_OLTRE_75_MEAN%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'IND_POP02_SU_POPTOT_PCT%' THEN 'contesto'
      WHEN codice_indicatore LIKE 'INCIDENZA_POP_3_14_PERC%' THEN 'contesto'
    END AS direzione
  FROM clean_input
),
precedenti AS (
  SELECT
    m.codice_indicatore,
    m.ambito,
    m.anno,
    COUNT(DISTINCT p.descrizione) AS n_desc_precedenti,
    MAX(p.descrizione) AS descrizione_recuperata,
    MAX(p.anno) AS anno_fonte
  FROM clean_input m
  JOIN read_parquet(
      '{root}/data/clean/opencivitas_glossario/*/opencivitas_glossario_*_clean.parquet',
      union_by_name=true
    ) p
    ON p.codice_indicatore = m.codice_indicatore
   AND p.ambito = m.ambito
   AND p.anno < m.anno
   AND p.descrizione IS NOT NULL
   AND trim(p.descrizione) <> ''
  WHERE m.descrizione IS NULL OR trim(m.descrizione) = ''
  GROUP BY m.codice_indicatore, m.ambito, m.anno
),
risolto AS (
  SELECT
    a.*,
    CASE
      WHEN a.descrizione IS NOT NULL AND trim(a.descrizione) <> '' THEN a.descrizione
      WHEN pr.n_desc_precedenti = 1 THEN pr.descrizione_recuperata
      ELSE NULL
    END AS descrizione_finale,
    CASE
      WHEN a.descrizione IS NOT NULL AND trim(a.descrizione) <> '' THEN 'fonte'
      WHEN pr.n_desc_precedenti = 1 THEN 'recuperata'
      ELSE 'mancante'
    END AS descrizione_stato,
    CASE
      WHEN (a.descrizione IS NULL OR trim(a.descrizione) = '')
       AND pr.n_desc_precedenti = 1 THEN pr.anno_fonte
    END AS descrizione_anno_fonte
  FROM arricchito a
  LEFT JOIN precedenti pr USING (codice_indicatore, ambito, anno)
)
SELECT
  codice_indicatore,
  descrizione_finale AS descrizione,
  tipo,
  categoria,
  funzione,
  ordine,
  anno,
  ambito,
  unita,
  definizione,
  direzione,
  descrizione_stato,
  descrizione_anno_fonte
FROM risolto
