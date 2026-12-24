# Dizionario dati

## opencivitas_fsc_enti_rso (support)

Anagrafica enti. Un record per ente.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente Sogei (chiave primaria) |
| denominazione | VARCHAR | Nome dell'ente |
| provincia | VARCHAR | Codice provincia a 3 cifre (es. `012`), non la sigla |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione; può essere `NULL` o `0` per righe aggregate o anomalie della fonte |
| codice_istat | VARCHAR | Codice ISTAT comune (6 cifre, nullable) da `comuni_master` |
| codice_catastale | VARCHAR | Codice catastale (nullable) da `comuni_master` |
| sigla_provincia | VARCHAR | Sigla provincia (nullable) da `comuni_master` |
| join_comuni_master_ok | BOOLEAN | TRUE se `codice_istat` è agganciato a `comuni_master` |
| match_comuni_master | VARCHAR | `nome_provincia`, `username` o NULL |
| livello_ente | VARCHAR | `comune`, `regione`, `nazionale` o `altro` (aggregati `ZZ999*`) |

Nota: l'anagrafica 2025 include 16 righe aggregate (`ZZ999REG*` e `ZZ999ITA*`) e 6 comuni con `regione_istat_cod=0` nel file sorgente. Per i comuni usare `livello_ente = 'comune'` (equivale a `username NOT LIKE 'ZZ999%'`). Il lookup `comuni_master` è uno snapshot 2026 esterno (`dataset-incubator`): su 2025 aggancia 6.554/6.557 comuni (`CASTEGNERO`, `LIRIO`, `NANTO` restano fuori). L'anagrafica FSC 2026 della fonte non contiene Roma: il perimetro resta quindi 2025.

## opencivitas_glossario (support)

Dizionario indicatori. Un record per indicatore/anno/ambito.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| codice_indicatore | VARCHAR | Codice univoco indicatore |
| descrizione | VARCHAR | Nome dell'indicatore (nullable: nella fonte 2023 manca per 38 codici) |
| tipo | VARCHAR | IND (indicatore) o DET (determinante) |
| categoria | VARCHAR | Categoria tematica |
| funzione | VARCHAR | Funzione di valutazione |
| anno | INTEGER | Anno di riferimento |
| ambito | VARCHAR | Ambito tematico |
| unita | VARCHAR | Unità di misura (curatela per i 15 indicatori di `mart_comuni`; NULL per gli altri codici) |
| definizione | VARCHAR | Definizione operativa (curatela per i 15 indicatori di `mart_comuni`; NULL per gli altri codici) |
| direzione | VARCHAR | `alta_migliore` / `bassa_migliore` / `contesto` (curatela; NULL se non definita) |
| descrizione_stato | VARCHAR | `fonte` (presente nell'anno), `recuperata` (da anno precedente univoco), `mancante` (nessun recupero sicuro) |
| descrizione_anno_fonte | INTEGER | Anno da cui è stata recuperata la descrizione (`recuperata`), altrimenti NULL |

## opencivitas_determinanti

Benchmarking comuni: spesa standard vs storica, performance, quadrante.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente canonico (per gli username troncati coincide con l'anagrafica enti quando il fallback è univoco) |
| username_fonte | VARCHAR | Username originale del file RDF (può essere troncato senza prefisso provincia) |
| comune | VARCHAR | Nome comune |
| provincia | VARCHAR | Codice provincia a 3 cifre |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione |
| codice_istat | VARCHAR | Codice ISTAT comune (nullable) |
| codice_catastale | VARCHAR | Codice catastale (nullable) da `comuni_master` |
| sigla_provincia | VARCHAR | Sigla provincia (nullable) da `comuni_master` |
| join_comuni_master_ok | BOOLEAN | TRUE se `codice_istat` è agganciato a `comuni_master` |
| popolazione | FLOAT | Popolazione derivata da `spesa_standard / spesa_standard_procapite` (non usare per mischiarla con la popolazione FSC) |
| spesa_standard_procapite | FLOAT | Spesa standard pro-capite |
| spesa_storica_procapite | FLOAT | Spesa storica pro-capite |
| livello_servizi | FLOAT | Indice livello servizi |
| livello_spesa | FLOAT | Indice livello spesa |
| quadrante | VARCHAR | `spesa_su_servizi_su` / `spesa_su_servizi_giu` / `spesa_giu_servizi_giu` / `spesa_giu_servizi_su` / `non_valutabile` |
| fascia_popolazione | VARCHAR | Fascia demografica calcolata sulla popolazione derivata |
| det_* / idx_* | FLOAT | Indici di contesto/determinanti, non valori assoluti; `det_densita` e `det_immobili` sono nulli nel 2017-2019 perché vuoti nel raw |
| livello_territoriale | VARCHAR | `comune` / `regione` / `nazionale` / `altro` — solo nel **clean**; il mart è solo comuni |
| join_enti_ok | BOOLEAN | True se la geografia è stata agganciata all'anagrafica enti |

## opencivitas_fsc_rso

FSC (Fondo di Solidarieta Comunale) multi-anno.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente Sogei (chiave con `anno`) |
| comune | VARCHAR | Nome comune |
| provincia | VARCHAR | Codice provincia a 3 cifre |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione |
| anno | INTEGER | Anno di riferimento (2019 assente; 2026 con Roma Capitale esclusa dal riparto standard) |
| codice_istat | VARCHAR | Codice ISTAT comune (nullable) |
| codice_catastale | VARCHAR | Codice catastale (nullable) da `comuni_master` |
| sigla_provincia | VARCHAR | Sigla provincia (nullable) da `comuni_master` |
| join_comuni_master_ok | BOOLEAN | TRUE se `codice_istat` è agganciato a `comuni_master` |
| popolazione | FLOAT | Popolazione FSC |
| capacita_fiscale | FLOAT | Capacita fiscale |
| fondo_perequativo | FLOAT | Fondo perequativo |
| dotazione_finale_fsc | FLOAT | Dotazione Finanziaria FSC |
| imu_tasi_standard | FLOAT | IMU/TASI standard |
| totale_risorse_storiche | FLOAT | Totale risorse storiche |
| fabbisogno_standard | FLOAT | Fabbisogno standard FSC (presente nel RAW 2017–2026; 100% valorizzato sui comuni) |
| dotazione_netta_fsc | FLOAT | Dotazione netta FSC |
| fondo_fsc_standard | FLOAT | Fondo FSC standard |
| fondo_fsc_storico | FLOAT | Fondo FSC storico |
| fondo_storico | FLOAT | Fondo storico |
| percentuale_standard | FLOAT | Percentuale standard |
| quota_di_alimentazione | FLOAT | Quota di alimentazione |
| risorse_aggiuntive | FLOAT | Risorse aggiuntive |
| risorse_servizi_sociali / risorse_asili_nido / risorse_trasporto_stud_disabili | FLOAT | Risorse per obiettivi di servizio (servizi sociali 2021–2024; asili nido e trasporto studenti disabili 2022–2024) |
| risorse_*_fels | FLOAT | Quote FELS (2025–2026) |
| contributo_piccoli_comuni, ristoro_imu_tasi, correttivo_449dbis, correttivo_450, totale_riduzioni_rettifiche | FLOAT | Altre componenti FSC |
| accantonamento_finale, effetto_perequazione, imu_standard, tasi_standard, risorse_storiche_di_riferimento, variazione_annuale_fsc, variazione_annuale_fsc_perc | FLOAT | Componenti presenti solo in alcuni anni (NULL dove assenti) |
| capacita_fiscale_procapite | FLOAT | Capacita fiscale pro-capite |
| fondo_perequativo_procapite | FLOAT | Fondo perequativo pro-capite |
| dotazione_finale_fsc_procapite | FLOAT | Dotazione FSC pro-capite |
| fabbisogno_standard_procapite | FLOAT | Fabbisogno standard pro-capite (nel MART) |
| join_enti_ok | BOOLEAN | True se la geografia è stata agganciata all'anagrafica enti |
| livello_territoriale | VARCHAR | `comune` / `regione` / `nazionale` / `altro` — solo nel **clean**; il mart è solo comuni |

Nota FSC: il CLEAN espone **tutte le 32 componenti** presenti nel RAW 2017–2026 (non più solo 6); le componenti assenti in un anno sono NULL. Il base mart `mart_compose_comuni` le espone tutte più i pro-capite principali (incluso `fabbisogno_standard_procapite`). Descrizioni, formule e codici ufficiali delle componenti (25/32 coperte dai metadati OpenCivitas 2023–2024; 7 mancanti documentate) sono in [`docs/fsc_components_dictionary.md`](fsc_components_dictionary.md). `FONDO_PEREQUATIVO` è segnato (negativo = contribuente netto); non usare il rapporto `fondo_perequativo / dotazione_finale_fsc` come quota (i metadati ufficiali definiscono `fondo_perequativo = fabbisogno standard − capacità fiscale` e `dotazione_finale_fsc` come somma di più componenti, incluso `QUOTA_DI_ALIMENTAZIONE`).

## opencivitas_indicatori

Indicatori di servizio multi-ambito, formato EAV.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente |
| anno | INTEGER | Anno di riferimento |
| ambito | VARCHAR | Ambito tematico |
| indicatore | VARCHAR | Codice indicatore |
| `valore_raw` | VARCHAR | Valore originale della fonte (trim; NULL se vuoto) |
| `valore_num` | FLOAT | Valore numerico parsato (NULL per vuoto/testo) |
| `stato_valore` | VARCHAR | `numerico` / `vuoto` / `testo` — il clean conserva tutte le righe della fonte |
| descrizione_indicatore | VARCHAR | Nome indicatore (nullable: in 2023 38 codici hanno descrizione vuota nella fonte) |
| tipo_indicatore | VARCHAR | IND o DET |
| categoria_indicatore | VARCHAR | Categoria |
| funzione_indicatore | VARCHAR | Funzione di valutazione |
| denominazione | VARCHAR | Nome ente |
| provincia | VARCHAR | Codice provincia a 3 cifre |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione |
| codice_istat | VARCHAR | Codice ISTAT comune (nullable) |
| codice_catastale | VARCHAR | Codice catastale (nullable) da `comuni_master` |
| sigla_provincia | VARCHAR | Sigla provincia (nullable) da `comuni_master` |
| join_comuni_master_ok | BOOLEAN | TRUE se `codice_istat` è agganciato a `comuni_master` |
| join_enti_ok | BOOLEAN | True se la geografia è stata agganciata all'anagrafica enti |
| join_metadati_ok | BOOLEAN | True se l'indicatore ha una voce nel glossario per lo stesso anno/ambito |
| livello_territoriale | VARCHAR | `comune` / `regione` / `nazionale` / `altro` — solo nel **clean**; il mart è solo comuni |

Nota: `mart_comuni` conserva ora anche i comuni non presenti nell'anagrafica 2025 (es. 116 nel 2017), con `join_enti_ok=false` e geografia nulla; `mart_indicatori` filtra `livello_territoriale='comune'` e produce statistiche sui soli comuni. `mart_comuni` contiene i valori base e `popolazione_fonte` (`fsc`), senza benchmark: media/mediana/percentili/delta stanno in `mart_benchmark_comuni` (long, `indicatore` = nome colonna di `mart_comuni`). `mart_indicatori_regioni` sostituisce i vecchi `core_*` e copre tutti gli indicatori IND sul perimetro `join_enti_ok`. Il CLEAN indicatori conserva tutte le righe (anche `stato_valore` `vuoto`/`testo`); i MART statistici usano i soli `numerico` ed espongono `n_valori_vuoti`/`n_valori_testo`.

## Determinanti (clean: tutte le variabili RAW)

Il CLEAN di `opencivitas_determinanti` espone **tutte le variabili del RAW** (129 colonne oltre alle derivate/geo):
le 26 colonne storiche mantengono il nome clean esistente (`spesa_standard`, `det_popolazione`, …), le altre
usano il nome raw in minuscolo (`f_abit_disp_mean_c`, `fl_dif_output_mag_0`, …) e i metadati di fonte hanno
suffisso `*_fonte` (`ente_fonte`, `regione_fonte_des`, …). Le colonne assenti in un anno restano NULL.
Dizionario completo con anni di disponibilità: [`docs/determinanti_raw_columns.md`](determinanti_raw_columns.md).

## Livello territoriale (clean vs mart)

Le fonti OpenCivitas includono, insieme ai comuni, **righe aggregate** (le 15
regioni RSO e ITALIA, più alcune aree). Per evitare doppi conteggi:

- il **clean** conserva tutte le righe della fonte e le marca con
  `livello_territoriale` (`comune` / `regione` / `nazionale` / `altro`);
- i **mart** `*_comuni` / `*_determinanti` filtrano `livello_territoriale = 'comune'`
  → contengono **solo comuni** (nessuna regione o ITALIA).

Per i totali regionali/nazionali usare le righe aggregate del clean (valori
ufficiali della fonte), non sommare i mart.

**Comuni senza geografia**: alcuni comuni non si agganciano all'anagrafica
(single-year 2025) — fusioni/abolizioni, oppure username troncati nella fonte
RDF. Nel clean/mart hanno `join_enti_ok = false`; i determinanti normalizzano lo
username canonico per i troncati non ambigui (`049SIF11OP` → `NA049SIF11OP`) e
conservano l'originale in `username_fonte`.

**Codice ISTAT**: `codice_istat` arriva dal lookup esterno `comuni_master`
(snapshot 2026 di `dataset-incubator`), con match su nome normalizzato +
provincia e fallback su username; è **nullable** con
`join_comuni_master_ok`. Sui comuni 2025 mancano 3 casi (`CASTEGNERO`, `LIRIO`,
`NANTO`). Non è una chiave obbligatoria dei mart né va usato per join esterni
senza gestire i NULL. `mart_comuni` conserva anche i comuni non agganciati: chi
legge il mart deve filtrare `join_enti_ok = true` se vuole la geografia.

## opencivitas_fprcm

Fondo di perequazione delle province, città metropolitane e province montane RSO, 2022–2026.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente |
| ente | VARCHAR | Nome ente |
| tipologia_ente | VARCHAR | `PROVINCIA` / `CITTAMETROPOLITANA` / `PROVINCIAMONTANA` |
| livello_ente | VARCHAR | `ente_area_vasta` / `aggregato` (clean; il mart filtra gli enti reali) |
| provincia | VARCHAR | Nome provincia (non codice) |
| provincia_istat_cod | INTEGER | Codice ISTAT provincia |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione |
| popolazione | FLOAT | Popolazione |
| capacita_fiscale | FLOAT | Capacità fiscale |
| fabbisogni_standard | FLOAT | Fabbisogni standard |
| contributo_fondamentali_prov | FLOAT | Contributo per funzioni fondamentali delle province |
| totale_contributi_fondi_correnti | FLOAT | Totale contributi e fondi correnti |
| compensazione_ipt, concorso_comma_418, concorso_finpubbl_2021, concorso_netto_finpubbl_2021/resid/riassegn/standard/storico | FLOAT | Componenti di calcolo del riparto FPRCM (tutte le 19 componenti sono nel clean e nel mart base) |
| contributo_comma_439 / 754 / 838, fondo_sper_riequilibrio_2018, riduzione_69milioni, risorse_aggiuntive | FLOAT | Altre componenti FPRCM |
| join_enti_ok | BOOLEAN | True se l'ente è agganciato all'anagrafica |
| capacita_fiscale_procapite | FLOAT | Capacità fiscale pro-capite (derivata, nel mart) |
| fabbisogni_standard_procapite | FLOAT | Fabbisogni standard pro-capite (derivata, nel mart) |
| contributo_fondamentali_procapite | FLOAT | Contributo funzioni fondamentali pro-capite (derivata, nel mart) |
| totale_contributi_fondi_correnti_procapite | FLOAT | Totale contributi e fondi correnti pro-capite (derivata, nel mart) |

Nota FPRCM: il CLEAN e il MART base espongono tutte le 19 componenti ufficiali; descrizioni, formule e codici sono in [`docs/fprcm_components_dictionary.md`](fprcm_components_dictionary.md) (fonte: metadato ufficiale OpenCivitas 2026 `2026_Metadati_FPRCM_01_2026_IT.xlsx`, copertura 19/19).

## Mart per schede Explorer

Oltre ai mart comunali/enti, ogni dataset principale espone mart aggregati pensati per i blocchi delle schede Explorer (KPI, serie, mappe, ranking). I mart di determinanti, FPRCM e indicatori sono generati dai soli comuni/enti con geografia (`join_enti_ok=true`). I mart FSC `serie` e `regioni` tengono separate due componenti: **totali e popolazione dalla riga aggregata ufficiale della fonte** (nazionale/regione) e **media, mediana e quota contribuenti netti dai comuni con geografia** (`n_comuni`); quindi i totali FSC coincidono con la fonte ufficiale e non con la somma dei comuni geocodificati.

| Mart | Granularità | Colonne principali |
|---|---|---|
| `opencivitas_fsc_rso__mart_fsc_serie` | anno | `neutralizzazione_rifiuti`, `roma_esclusa`, `regime_metodo`, `n_comuni`, `popolazione`, `fsc_totale`, `fsc_procapite`, `fsc_procapite_media_comunale`, `fsc_procapite_mediana_comunale`, `capacita_fiscale_procapite`, `capacita_fiscale_procapite_media_comunale`, `capacita_fiscale_procapite_mediana_comunale`, `fondo_perequativo_procapite`, `fondo_perequativo_procapite_media_comunale`, `fondo_perequativo_procapite_mediana_comunale`, `quota_contribuenti_netti` |
| `opencivitas_fsc_rso__mart_fsc_regioni` | anno × regione | come `mart_fsc_serie` più `regione_istat_cod` e popolazione/aggregati della regione |
| `opencivitas_indicatori__mart_indicatori` | anno × ambito × indicatore | `n_comuni`, `n_comuni_perimetro`, `copertura_pct`, `n_valori_vuoti`, `n_valori_testo`, `media`, `mediana`, `dev_std`, `minimo`, `massimo`, `q25`, `q75`, `descrizione` |
| `opencivitas_indicatori__mart_benchmark_comuni` | anno × comune × indicatore | `valore`, `n_comuni`, `media_nazionale`, `mediana_nazionale`, `q25_nazionale`, `q75_nazionale`, `percentile`, `delta_vs_media`, `delta_vs_media_pct` |
| `opencivitas_indicatori__mart_indicatori_regioni` | anno × regione × ambito × indicatore | `regione_istat_cod`, `n_comuni`, `n_comuni_perimetro`, `copertura_pct`, `n_valori_vuoti`, `n_valori_testo`, `media`, `mediana`, `descrizione` |
| `opencivitas_indicatori__mart_comune_anno` | comune × anno (6 anni: 2017–2019, 2021–2023) | pannello cross-domain: `ha_fsc`, `ha_determinanti`, `popolazione_fonte`, `popolazione` (NULL nel 2019), FSC + determinanti + 3 indicatori core (`raccolta_differenziata_pct`, `mq_scuole_per_ab`, `servizi_sociali_pct`), `fabbisogno_standard`/`_procapite`, `regime_metodo`; per finanza × servizi filtrare `ha_fsc = true` (5 anni) |
| `opencivitas_determinanti__mart_determinanti_serie` | anno | `n_comuni`, `spesa_standard_procapite_media`, `spesa_standard_procapite_mediana`, `spesa_storica_procapite_media`, `spesa_storica_procapite_mediana`, `livello_servizi_media`, `livello_spesa_media`, `quota_non_valutabile`, `quota_spesa_*_servizi_*` |
| `opencivitas_determinanti__mart_determinanti_regioni` | anno × regione | come `mart_determinanti_serie` più `regione_istat_cod` |
| `opencivitas_fprcm__mart_fprcm_serie` | anno | `n_enti`, `popolazione`, `capacita_fiscale_procapite`, `fabbisogni_standard_procapite`, `contributi_correnti_procapite` |
| `opencivitas_fprcm__mart_fprcm_regioni` | anno × regione | come `mart_fprcm_serie` più `regione_istat_cod` |

Le schede possono usare anche i mart esistenti per ranking e dettaglio: `mart_compose_comuni` (FSC), `mart_comuni` (indicatori), `mart_determinanti`, `mart_compose_province` (FPRCM).

**Rotture FSC esplicite nei mart Explorer:** `mart_compose_comuni`, `mart_fsc_serie` e `mart_fsc_regioni` espongono `neutralizzazione_rifiuti` (True dal 2021), `roma_esclusa` (True nel 2026) e `regime_metodo` (`2017_2020_pre_neutralizzazione`, `2021_2025_rifiuti_neutralizzati`, `2026_roma_esclusa`). Le card devono usare questi flag o dichiarare la rottura: 2019 è assente e 2026 non è confrontabile con gli anni precedenti.
