"""Regressioni sui contratti dei mart (senza richiedere out/ né rete).

Questi test proteggono i filtri e i flag che hanno causato problemi reali:
- mart_indicatori deve restare sui soli comuni;
- i mart Explorer devono usare join_enti_ok=true;
- mart_comuni non deve scartare i comuni non agganciati;
- i mart FSC devono esporre le rotture 2021/2026;
- il fallback username dei determinanti non deve applicarsi ai codici prefissati.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

EXPLORER_MARTS = {
    "datasets/opencivitas-fsc-rso/dataset.yml": [
        "mart_fsc_serie",
        "mart_fsc_regioni",
    ],
    "datasets/opencivitas-indicatori/dataset.yml": [
        "mart_indicatori_regioni",
    ],
    "datasets/opencivitas-determinanti/dataset.yml": [
        "mart_determinanti_serie",
        "mart_determinanti_regioni",
    ],
    "datasets/opencivitas-fprcm/dataset.yml": [
        "mart_fprcm_serie",
        "mart_fprcm_regioni",
    ],
}


def _read(rel: str) -> str:
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


@pytest.mark.regression
def test_mart_indicatori_filtra_solo_comuni() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_indicatori.sql")
    assert "livello_territoriale = 'comune'" in sql


@pytest.mark.regression
def test_mart_comuni_conserva_non_agganciati() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_comuni.sql")
    assert "join_enti_ok" in sql
    assert "WHERE comune IS NOT NULL" not in sql


@pytest.mark.regression
def test_determinanti_fallback_solo_su_username_troncati() -> None:
    sql = _read("datasets/opencivitas-determinanti/sql/clean.sql")
    assert "regexp_matches(p.username, '^[0-9]{3}SIF')" in sql
    assert "COALESCE(e.username, en.username, p.username) AS username" in sql


@pytest.mark.regression
@pytest.mark.parametrize("config_rel", sorted(EXPLORER_MARTS))
def test_explorer_marts_dichiarati_e_con_join_enti_ok(config_rel: str) -> None:
    config = yaml.safe_load(_read(config_rel))
    required = set(config["mart"]["required_tables"])
    tables = {t["name"]: t["sql"] for t in config["mart"]["tables"]}
    for mart in EXPLORER_MARTS[config_rel]:
        assert mart in required
        assert mart in tables
        sql = _read(str(Path(config_rel).parent / tables[mart]))
        assert "join_enti_ok" in sql, f"{mart}: manca il filtro join_enti_ok"


@pytest.mark.regression
@pytest.mark.parametrize(
    "rel",
    [
        "datasets/opencivitas-fsc-rso/sql/mart_compose.sql",
        "datasets/opencivitas-fsc-rso/sql/mart_fsc_serie.sql",
        "datasets/opencivitas-fsc-rso/sql/mart_fsc_regioni.sql",
    ],
)
def test_fsc_explorer_marts_espongono_rotture_2021_2026(rel: str) -> None:
    sql = _read(rel)
    assert "neutralizzazione_rifiuti" in sql
    assert "roma_esclusa" in sql
    assert "regime_metodo" in sql


@pytest.mark.regression
@pytest.mark.parametrize(
    "rel",
    [
        "datasets/opencivitas-fsc-rso/sql/mart_fsc_regioni.sql",
        "datasets/opencivitas-determinanti/sql/mart_determinanti_regioni.sql",
        "datasets/opencivitas-fprcm/sql/mart_fprcm_regioni.sql",
    ],
)
def test_mart_regionali_espongono_codice_regione(rel: str) -> None:
    assert "regione_istat_cod" in _read(rel)


@pytest.mark.regression
@pytest.mark.parametrize(
    "rel",
    [
        "datasets/opencivitas-determinanti/sql/mart_determinanti_serie.sql",
        "datasets/opencivitas-determinanti/sql/mart_determinanti_regioni.sql",
    ],
)
def test_determinanti_aggregati_espongono_quote_quadranti(rel: str) -> None:
    sql = _read(rel)
    for col in (
        "quota_spesa_su_servizi_su",
        "quota_spesa_su_servizi_giu",
        "quota_spesa_giu_servizi_giu",
        "quota_spesa_giu_servizi_su",
    ):
        assert col in sql


@pytest.mark.regression
def test_fsc_serie_usa_totali_ufficiali_e_tre_misure() -> None:
    sql = _read("datasets/opencivitas-fsc-rso/sql/mart_fsc_serie.sql")
    assert "livello_territoriale = 'nazionale'" in sql
    assert "fsc_procapite_media_comunale" in sql
    assert "fsc_procapite_mediana_comunale" in sql
    assert "MEDIAN(" in sql


@pytest.mark.regression
def test_fsc_regioni_usa_totali_ufficiali_codice_regione_e_mediana() -> None:
    sql = _read("datasets/opencivitas-fsc-rso/sql/mart_fsc_regioni.sql")
    assert "livello_territoriale = 'regione'" in sql
    assert "regione_istat_cod" in sql
    assert "fsc_procapite_media_comunale" in sql
    assert "fsc_procapite_mediana_comunale" in sql
    assert "MEDIAN(" in sql


@pytest.mark.regression
def test_mart_comuni_recupera_rifiuti_2018() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_comuni.sql")
    assert "RIFIUTI_URBANI%P_KG%" in sql


@pytest.mark.regression
def test_mart_comuni_base_senza_benchmark_e_con_servizi_sociali() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_comuni.sql")
    assert "servizi_sociali_pct" in sql
    assert "popolazione_fonte" in sql
    assert "percent_rank" not in sql
    assert "media_naz_raccolta" not in sql


@pytest.mark.regression
def test_mart_benchmark_comuni_long_con_statistiche_nazionali() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_benchmark_comuni.sql")
    assert "UNPIVOT" in sql
    assert "media_nazionale" in sql
    assert "mediana_nazionale" in sql
    assert "percentile" in sql
    assert "delta_vs_media" in sql


@pytest.mark.regression
def test_mart_indicatori_espone_perimetro_e_copertura() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_indicatori.sql")
    assert "n_comuni_perimetro" in sql
    assert "copertura_pct" in sql


@pytest.mark.regression
def test_mart_indicatori_regioni_generalizzato_con_codice_regione() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_indicatori_regioni.sql")
    assert "regione_istat_cod" in sql
    assert "n_comuni_perimetro" in sql
    assert "copertura_pct" in sql
    assert "PERC_COPERTURA_SOC" not in sql


@pytest.mark.regression
def test_mart_comune_anno_pannello_cross_domain_con_flag_fsc() -> None:
    sql = _read("datasets/opencivitas-indicatori/sql/mart_comune_anno.sql")
    assert "ha_fsc" in sql
    assert "ha_determinanti" in sql
    assert "popolazione_fonte" in sql
    assert "regime_metodo" in sql
    assert "{support.fsc_rso.mart.mart_compose_comuni}" in sql
    assert "{support.determinanti.mart.mart_determinanti}" in sql
    for col in ("raccolta_differenziata_pct", "mq_scuole_per_ab", "servizi_sociali_pct"):
        assert col in sql


@pytest.mark.regression
def test_mart_metadati_espone_unita_definizione_direzione() -> None:
    config = yaml.safe_load(_read("support/opencivitas-glossario/dataset.yml"))
    sql = _read("support/opencivitas-glossario/sql/mart.sql")
    required = config["mart"]["validate"]["table_rules"]["mart_metadati"]["required_columns"]
    for col in ("unita", "definizione", "direzione"):
        assert col in required
        assert col in sql
    assert "PERC_COPERTURA_SOC" in sql


@pytest.mark.regression
def test_glossario_curatela_completa_per_tutti_gli_indicatori_core() -> None:
    """Unità, definizione e direzione coprono lo stesso insieme di indicatori."""
    sql = _read("support/opencivitas-glossario/sql/mart.sql")
    pattern = re.compile(
        r"WHEN\s+(codice_indicatore\s+(?:LIKE|=)\s+'[^']+')\s+THEN", re.DOTALL
    )

    def conditions(alias: str) -> set[str]:
        head, _, _ = sql.partition(f"END AS {alias}")
        block = head.rsplit("CASE", 1)[1]
        return set(pattern.findall(block))

    unita = conditions("unita")
    definizione = conditions("definizione")
    direzione = conditions("direzione")
    assert len(unita) == 15
    assert direzione == definizione == unita
    assert "codice_indicatore LIKE 'M_REFEZIONE_PERC%'" in direzione
    assert "codice_indicatore LIKE 'M_TRASPORTO_UTENTI_PERC%'" in direzione


@pytest.mark.regression
def test_dizionari_fsc_e_determinanti_anni_corretti() -> None:
    """Regressione review #30: anni RAW verificati sui dati, non dedotti."""
    fsc_rows = {}
    for line in _read("docs/fsc_components_dictionary.md").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        raw = cells[1].strip("`")
        fsc_rows[raw] = cells[7] if len(cells) >= 8 else cells[2]

    expected_fsc = {
        "CONTRIBUTO_PICCOLI_COMUNI": "2020, 2021, 2022, 2023, 2024, 2025, 2026",
        "RISORSE_AGGIUNTIVE": "2020, 2021, 2022, 2023, 2024, 2025, 2026",
        "RISORSE_SERVIZI_SOCIALI": "2021, 2022, 2023, 2024",
        "RISORSE_ASILI_NIDO": "2022, 2023, 2024",
        "RISORSE_TRASPORTO_STUD_DISABILI": "2022, 2023, 2024",
        "VARIAZIONE_ANNUALE_FSC": "2018, 2020, 2021",
        "VARIAZIONE_ANNUALE_FSC_PERC": "2018, 2020, 2021",
    }
    for raw, years in expected_fsc.items():
        assert fsc_rows.get(raw) == years, f"{raw}: {fsc_rows.get(raw)!r} != {years!r}"

    det_rows = {}
    for line in _read("docs/determinanti_raw_columns.md").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        det_rows[cells[0].strip("`")] = cells[3]
    for raw in ("F_DENSITA_MEAN", "F_IMMOBILI_TOTALI_P"):
        assert det_rows[raw] == "2021, 2022, 2023"

    for rel in ("docs/fsc_components_dictionary.md", "docs/fprcm_components_dictionary.md"):
        assert "_local/dossiers" not in _read(rel)


@pytest.mark.regression
def test_fsc_clean_espone_tutte_le_componenti_del_raw() -> None:
    config = yaml.safe_load(_read("datasets/opencivitas-fsc-rso/dataset.yml"))
    clean_sql = _read("datasets/opencivitas-fsc-rso/sql/clean.sql")
    mart_sql = _read("datasets/opencivitas-fsc-rso/sql/mart_compose.sql")
    components = [
        "ACCANTONAMENTO_FINALE", "CAPACITA_FISCALE", "CONTRIBUTO_PICCOLI_COMUNI",
        "CORRETTIVO_449DBIS", "CORRETTIVO_450", "DOTAZIONE_FINALE_FSC",
        "DOTAZIONE_NETTA_FSC", "EFFETTO_PEREQUAZIONE", "FABBISOGNO_STANDARD",
        "FONDO_FSC_STANDARD", "FONDO_FSC_STORICO", "FONDO_PEREQUATIVO",
        "FONDO_STORICO", "IMU_STANDARD", "IMU_TASI_STANDARD",
        "PERCENTUALE_STANDARD", "POPOLAZIONE", "QUOTA_DI_ALIMENTAZIONE",
        "RISORSE_AGGIUNTIVE", "RISORSE_ASILI_NIDO", "RISORSE_ASILI_NIDO_FELS",
        "RISORSE_SERVIZI_SOCIALI", "RISORSE_SERVIZI_SOCIALI_FELS",
        "RISORSE_STORICHE_DI_RIFERIMENTO", "RISORSE_TRASPORTO_STUD_DISABILI",
        "RISORSE_TRASP_STUD_DISABILI_FELS", "RISTORO_IMU_TASI", "TASI_STANDARD",
        "TOTALE_RIDUZIONI_RETTIFICHE", "TOTALE_RISORSE_STORICHE",
        "VARIAZIONE_ANNUALE_FSC", "VARIAZIONE_ANNUALE_FSC_PERC",
    ]
    for comp in components:
        assert f"'{comp}'" in clean_sql
    for col in ("fabbisogno_standard", "fondo_fsc_standard", "dotazione_netta_fsc"):
        assert col in config["clean"]["required_columns"]
        assert col in mart_sql
    assert "fabbisogno_standard_procapite" in mart_sql


@pytest.mark.regression
def test_mart_metadati_traccia_backfill_descrizioni() -> None:
    config = yaml.safe_load(_read("support/opencivitas-glossario/dataset.yml"))
    sql = _read("support/opencivitas-glossario/sql/mart.sql")
    for col in ("descrizione_stato", "descrizione_anno_fonte"):
        assert col in config["mart"]["validate"]["table_rules"]["mart_metadati"]["required_columns"]
        assert col in sql
    assert "n_desc_precedenti = 1" in sql
    assert "'recuperata'" in sql and "'mancante'" in sql and "'fonte'" in sql


@pytest.mark.regression
def test_fprcm_components_dictionary_copre_tutte_le_componenti() -> None:
    dictionary = _read("docs/fprcm_components_dictionary.md")
    for raw in (
        "POPOLAZIONE", "CAPACITA_FISCALI", "FABBISOGNI_STANDARD",
        "CONTRIBUTO_FONDAMENTALI_PROV", "TOTALE_CONTR_FONDI_CORR_2021",
        "COMPENSAZIONE_IPT", "CONCORSO_COMMA_418", "CONCORSO_FINPUBBL_2021",
        "CONCORSO_NETTO_FINPUBBL_2021", "CONCORSO_NETTO_FINPUBBL_RESID",
        "CONCORSO_NETTO_FINPUBBL_RIASSEGN", "CONCORSO_NETTO_FINPUBBL_STANDARD",
        "CONCORSO_NETTO_FINPUBBL_STORICO", "CONTRIBUTO_COMMA_439",
        "CONTRIBUTO_COMMA_754", "CONTRIBUTO_COMMA_838",
        "FONDO_SPER_RIEQUILIBRIO_2018", "RIDUZIONE_69MILIONI", "RISORSE_AGGIUNTIVE",
    ):
        assert f"`{raw}`" in dictionary
    for clean in ("fabbisogni_standard", "compensazione_ipt", "risorse_aggiuntive", "concorso_netto_finpubbl_resid"):
        assert f"`{clean}`" in dictionary
    assert "19/19" in dictionary


@pytest.mark.regression
def test_fsc_components_dictionary_copre_tutte_le_componenti() -> None:
    dictionary = _read("docs/fsc_components_dictionary.md")
    for raw in (
        "POPOLAZIONE", "CAPACITA_FISCALE", "FONDO_PEREQUATIVO",
        "DOTAZIONE_FINALE_FSC", "DOTAZIONE_NETTA_FSC", "FABBISOGNO_STANDARD",
        "FONDO_FSC_STANDARD", "FONDO_FSC_STORICO", "QUOTA_DI_ALIMENTAZIONE",
        "RISORSE_SERVIZI_SOCIALI", "RISORSE_ASILI_NIDO_FELS",
        "EFFETTO_PEREQUAZIONE", "VARIAZIONE_ANNUALE_FSC_PERC",
    ):
        assert f"`{raw}`" in dictionary
    for clean in ("fabbisogno_standard", "dotazione_netta_fsc", "quota_di_alimentazione"):
        assert f"`{clean}`" in dictionary
    assert "25/32" in dictionary


@pytest.mark.regression
def test_support_enti_fsc_espone_livello_ente() -> None:
    config = yaml.safe_load(_read("support/opencivitas-fsc-enti-rso/dataset.yml"))
    sql = _read("support/opencivitas-fsc-enti-rso/sql/mart.sql")
    assert "livello_ente" in sql
    assert "ZZ999ITA" in sql
    assert "ZZ999REG" in sql
    assert "livello_ente" in config["mart"]["validate"]["table_rules"]["mart_enti"]["required_columns"]


@pytest.mark.regression
def test_fprcm_clean_espone_tutte_le_componenti_e_filtra_aggregati_nei_mart() -> None:
    config = yaml.safe_load(_read("datasets/opencivitas-fprcm/dataset.yml"))
    clean_sql = _read("datasets/opencivitas-fprcm/sql/clean.sql")
    mart_sql = _read("datasets/opencivitas-fprcm/sql/mart_compose.sql")
    for comp in (
        "COMPENSAZIONE_IPT", "CONCORSO_COMMA_418", "CONCORSO_FINPUBBL_2021",
        "CONCORSO_NETTO_FINPUBBL_2021", "CONCORSO_NETTO_FINPUBBL_RESID",
        "CONCORSO_NETTO_FINPUBBL_RIASSEGN", "CONCORSO_NETTO_FINPUBBL_STANDARD",
        "CONCORSO_NETTO_FINPUBBL_STORICO", "CONTRIBUTO_COMMA_439",
        "CONTRIBUTO_COMMA_754", "CONTRIBUTO_COMMA_838",
        "FONDO_SPER_RIEQUILIBRIO_2018", "RIDUZIONE_69MILIONI", "RISORSE_AGGIUNTIVE",
    ):
        assert f"'{comp}'" in clean_sql
    for col in ("compensazione_ipt", "risorse_aggiuntive", "livello_ente"):
        assert col in config["clean"]["required_columns"]
        assert col in clean_sql
    assert "livello_ente = 'ente_area_vasta'" in mart_sql
    assert "totale_contributi_fondi_correnti_procapite" in mart_sql
    for rel in (
        "datasets/opencivitas-fprcm/sql/mart_fprcm_serie.sql",
        "datasets/opencivitas-fprcm/sql/mart_fprcm_regioni.sql",
    ):
        assert "livello_ente = 'ente_area_vasta'" in _read(rel)


@pytest.mark.regression
def test_support_enti_fprcm_espone_tutte_le_colonne_e_non_filtra_aggregati() -> None:
    config = yaml.safe_load(_read("support/opencivitas-fprcm-enti/dataset.yml"))
    sql = _read("support/opencivitas-fprcm-enti/sql/clean.sql")
    for col in (
        "codice_ministero_interno", "anno_inizio", "anno_fine",
        "denominazione_prov", "livello_ente", "comune_istat_cod", "comune_catasto_cod",
    ):
        assert col in config["clean"]["required_columns"]
        assert col in sql
    assert 'cast_bigint("CODICE_MINISTERO_INTERNO")' in sql
    assert "ENTE_TIPOLOGIA\") IN" not in sql
    assert "ZZ999%" in sql


@pytest.mark.regression
def test_clean_sql_usa_macro_standard_senza_try_cast_o_trim() -> None:
    clean_sqls = sorted((REPO_ROOT / "datasets").glob("*/sql/clean.sql"))
    clean_sqls += sorted((REPO_ROOT / "support").glob("*/sql/clean.sql"))
    assert len(clean_sqls) == 7
    for path in clean_sqls:
        sql = path.read_text(encoding="utf-8")
        assert "TRY_CAST" not in sql, f"{path}: usa cast_double/cast_int/cast_bigint"
        assert "trim(" not in sql.lower(), f"{path}: usa normalize_string"


@pytest.mark.regression
def test_indicatori_dichiara_dipendenze_cross_dataset_con_placeholder() -> None:
    config = yaml.safe_load(_read("datasets/opencivitas-indicatori/dataset.yml"))
    supports = {s["name"]: s for s in config["support"]}
    assert supports["fsc_rso"]["type"] == "dataset"
    assert supports["fsc_rso"]["config"] == "../opencivitas-fsc-rso/dataset.yml"
    assert supports["fsc_rso"]["years"] == [2017, 2018, 2021, 2022, 2023]
    assert supports["determinanti"]["type"] == "dataset"
    assert supports["determinanti"]["config"] == "../opencivitas-determinanti/dataset.yml"
    assert supports["determinanti"]["years"] == [2017, 2018, 2019, 2021, 2022, 2023]
    for rel in (
        "datasets/opencivitas-indicatori/sql/clean.sql",
        "datasets/opencivitas-indicatori/sql/mart_comuni.sql",
        "datasets/opencivitas-indicatori/sql/mart_comune_anno.sql",
    ):
        sql = _read(rel)
        assert "{root}/data/mart/opencivitas_fsc_rso" not in sql
        assert "{root}/data/mart/opencivitas_determinanti" not in sql
    assert "{support.fsc_rso.mart.mart_compose_comuni}" in _read(
        "datasets/opencivitas-indicatori/sql/mart_comuni.sql"
    )
    assert "{support.fsc_rso.mart.mart_compose_comuni}" in _read(
        "datasets/opencivitas-indicatori/sql/mart_comune_anno.sql"
    )
    assert "{support.determinanti.mart.mart_determinanti}" in _read(
        "datasets/opencivitas-indicatori/sql/mart_comune_anno.sql"
    )


@pytest.mark.regression
def test_determinanti_clean_espone_tutte_le_variabili_raw() -> None:
    config = yaml.safe_load(_read("datasets/opencivitas-determinanti/dataset.yml"))
    clean_sql = _read("datasets/opencivitas-determinanti/sql/clean.sql")
    preprocess = _read("datasets/opencivitas-determinanti/preprocess.py")
    for col in (
        "f_abit_disp_mean_c", "f_asilo_nido", "f_costo_lav_scost_amm",
        "descr_non_valutabile_out_tot", "serv_no_valut_out_tot",
        "ente_fonte", "regione_fonte_des", "anno_inizio",
    ):
        assert col in config["clean"]["required_columns"]
        assert col in clean_sql
    for raw in ("F_ABIT_DISP_MEAN_C", "F_ASILO_NIDO", "DESCR_NON_VALUTABILE_OUT_TOT"):
        assert f'"{raw}"' in preprocess
    assert (REPO_ROOT / "docs" / "determinanti_raw_columns.md").is_file()


@pytest.mark.regression
def test_support_enti_usa_comuni_master_con_codice_istat_nullable() -> None:
    config = yaml.safe_load(_read("support/opencivitas-fsc-enti-rso/dataset.yml"))
    ext = next(s for s in config["support"] if s["name"] == "comuni_master")
    assert ext["type"] == "external"
    assert ext["repo"] == "dataset-incubator"
    assert ext["slug"] == "comuni_master"
    assert ext["layer"] == "clean"
    assert ext["years"] == [2026]
    sql = _read("support/opencivitas-fsc-enti-rso/sql/clean.sql")
    assert "{support.comuni_master.path}" in sql
    assert "join_comuni_master_ok" in sql
    assert "codice_istat" not in config["clean"]["validate"]["not_null"]
    assert "codice_istat" not in config["mart"]["validate"]["table_rules"]["mart_enti"]["primary_key"]


@pytest.mark.regression
@pytest.mark.parametrize(
    ("config_rel", "clean_rel", "mart_rel"),
    [
        (
            "datasets/opencivitas-fsc-rso/dataset.yml",
            "datasets/opencivitas-fsc-rso/sql/clean.sql",
            "datasets/opencivitas-fsc-rso/sql/mart_compose.sql",
        ),
        (
            "datasets/opencivitas-determinanti/dataset.yml",
            "datasets/opencivitas-determinanti/sql/clean.sql",
            "datasets/opencivitas-determinanti/sql/mart_determinanti.sql",
        ),
        (
            "datasets/opencivitas-indicatori/dataset.yml",
            "datasets/opencivitas-indicatori/sql/clean.sql",
            "datasets/opencivitas-indicatori/sql/mart_comuni.sql",
        ),
    ],
)
def test_codice_istat_propagato_con_flag(
    config_rel: str, clean_rel: str, mart_rel: str
) -> None:
    config = yaml.safe_load(_read(config_rel))
    clean_sql = _read(clean_rel)
    mart_sql = _read(mart_rel)
    assert "codice_istat" in clean_sql
    assert "join_comuni_master_ok" in clean_sql
    assert "codice_istat" in mart_sql
    assert "join_comuni_master_ok" in mart_sql
    assert "codice_istat" in config["clean"]["required_columns"]
    assert "join_comuni_master_ok" in config["clean"]["required_columns"]
    assert "codice_istat" not in config["clean"]["validate"].get("not_null", [])
