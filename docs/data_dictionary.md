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

Nota: l'anagrafica 2025 include 16 righe aggregate (`ZZ999REG*` e `ZZ999ITA*`) e 6 comuni con `regione_istat_cod=0` nel file sorgente. Per i comuni usare `username NOT LIKE 'ZZ999%'`. Il lookup `comuni_master` è uno snapshot 2026 esterno (`dataset-incubator`): su 2025 aggancia 6.554/6.557 comuni (`CASTEGNERO`, `LIRIO`, `NANTO` restano fuori). L'anagrafica FSC 2026 della fonte non contiene Roma: il perimetro resta quindi 2025.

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
| capacita_fiscale_procapite | FLOAT | Capacita fiscale pro-capite |
| fondo_perequativo_procapite | FLOAT | Fondo perequativo pro-capite |
| dotazione_finale_fsc_procapite | FLOAT | Dotazione FSC pro-capite |
| join_enti_ok | BOOLEAN | True se la geografia è stata agganciata all'anagrafica enti |
| livello_territoriale | VARCHAR | `comune` / `regione` / `nazionale` / `altro` — solo nel **clean**; il mart è solo comuni |

Nota FSC: `FONDO_PEREQUATIVO` è segnato (negativo = contribuente netto); non usare il rapporto `fondo_perequativo / dotazione_finale_fsc` come quota (i metadati ufficiali definiscono `fondo_perequativo = fabbisogno standard − capacità fiscale` e `dotazione_finale_fsc` come somma di più componenti, incluso `QUOTA_DI_ALIMENTAZIONE`).

## opencivitas_indicatori

Indicatori di servizio multi-ambito, formato EAV.

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| username | VARCHAR | Codice ente |
| anno | INTEGER | Anno di riferimento |
| ambito | VARCHAR | Ambito tematico |
| indicatore | VARCHAR | Codice indicatore |
| valore_num | FLOAT | Valore numerico |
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

Nota: `mart_comuni` conserva ora anche i comuni non presenti nell'anagrafica 2025 (es. 116 nel 2017), con `join_enti_ok=false` e geografia nulla; `mart_indicatori` filtra `livello_territoriale='comune'` e produce statistiche sui soli comuni.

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
| provincia | VARCHAR | Nome provincia (non codice) |
| provincia_istat_cod | INTEGER | Codice ISTAT provincia |
| regione | VARCHAR | Nome regione |
| regione_istat_cod | INTEGER | Codice ISTAT regione |
| popolazione | FLOAT | Popolazione |
| capacita_fiscale | FLOAT | Capacità fiscale |
| fabbisogni_standard | FLOAT | Fabbisogni standard |
| contributo_fondamentali_prov | FLOAT | Contributo per funzioni fondamentali delle province |
| totale_contributi_fondi_correnti | FLOAT | Totale contributi e fondi correnti |
| join_enti_ok | BOOLEAN | True se l'ente è agganciato all'anagrafica |
| capacita_fiscale_procapite | FLOAT | Capacità fiscale pro-capite (derivata, nel mart) |
| fabbisogni_standard_procapite | FLOAT | Fabbisogni standard pro-capite (derivata, nel mart) |
| contributo_fondamentali_procapite | FLOAT | Contributo funzioni fondamentali pro-capite (derivata, nel mart) |

## Mart per schede Explorer

Oltre ai mart comunali/enti, ogni dataset principale espone mart aggregati pensati per i blocchi delle schede Explorer (KPI, serie, mappe, ranking). Tutti i nuovi mart aggregati sono generati dai soli comuni/enti con geografia (`join_enti_ok=true`); le serie e le sintesi regionali usano lo stesso perimetro, quindi i loro totali coincidono.

| Mart | Granularità | Colonne principali |
|---|---|---|
| `opencivitas_fsc_rso__mart_fsc_serie` | anno | `neutralizzazione_rifiuti`, `roma_esclusa`, `regime_metodo`, `n_comuni`, `popolazione`, `fsc_totale`, `fsc_procapite`, `capacita_fiscale_procapite`, `fondo_perequativo_procapite`, `quota_contribuenti_netti` |
| `opencivitas_fsc_rso__mart_fsc_regioni` | anno × regione | `neutralizzazione_rifiuti`, `roma_esclusa`, `regime_metodo`, `n_comuni`, `popolazione`, `fsc_procapite`, `capacita_fiscale_procapite`, `fondo_perequativo_procapite`, `quota_contribuenti_netti` |
| `opencivitas_indicatori__mart_indicatori_core_serie` | anno × indicatore (`raccolta_differenziata`, `spazi_scolastici`, `servizi_sociali`) | `n_comuni`, `copertura_pct`, `media`, `mediana` |
| `opencivitas_indicatori__mart_indicatori_core_regioni` | anno × regione × indicatore | `n_comuni`, `copertura_pct`, `media`, `mediana` |
| `opencivitas_determinanti__mart_determinanti_serie` | anno | `n_comuni`, `spesa_standard_procapite_mediana`, `spesa_storica_procapite_mediana`, `quota_non_valutabile` |
| `opencivitas_determinanti__mart_determinanti_regioni` | anno × regione | `n_comuni`, `spesa_standard_procapite_mediana`, `spesa_storica_procapite_mediana`, `quota_non_valutabile` |
| `opencivitas_fprcm__mart_fprcm_serie` | anno | `n_enti`, `popolazione`, `capacita_fiscale_procapite`, `fabbisogni_standard_procapite`, `contributi_correnti_procapite` |
| `opencivitas_fprcm__mart_fprcm_regioni` | anno × regione | `n_enti`, `popolazione`, `capacita_fiscale_procapite`, `fabbisogni_standard_procapite`, `contributi_correnti_procapite` |

Le schede possono usare anche i mart esistenti per ranking e dettaglio: `mart_compose_comuni` (FSC), `mart_comuni` (indicatori), `mart_determinanti`, `mart_compose_province` (FPRCM).

**Rotture FSC esplicite nei mart Explorer:** `mart_fsc_serie` e `mart_fsc_regioni` espongono `neutralizzazione_rifiuti` (True dal 2021), `roma_esclusa` (True nel 2026) e `regime_metodo` (`2017_2020_pre_neutralizzazione`, `2021_2025_rifiuti_neutralizzati`, `2026_roma_esclusa`). Le card devono usare questi flag o dichiarare la rottura: 2019 è assente e 2026 non è confrontabile con gli anni precedenti. `mart_compose_comuni` resta la tabella di dettaglio comunale senza flag di regime.
