"""Regressioni sui contratti dei mart (senza richiedere out/ né rete).

Questi test proteggono i filtri e i flag che hanno causato problemi reali:
- mart_indicatori deve restare sui soli comuni;
- i mart Explorer devono usare join_enti_ok=true;
- mart_comuni non deve scartare i comuni non agganciati;
- i mart FSC devono esporre le rotture 2021/2026;
- il fallback username dei determinanti non deve applicarsi ai codici prefissati.
"""

from __future__ import annotations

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
        "mart_indicatori_core_serie",
        "mart_indicatori_core_regioni",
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
        "datasets/opencivitas-fsc-rso/sql/mart_fsc_serie.sql",
        "datasets/opencivitas-fsc-rso/sql/mart_fsc_regioni.sql",
    ],
)
def test_fsc_explorer_marts_espongono_rotture_2021_2026(rel: str) -> None:
    sql = _read(rel)
    assert "neutralizzazione_rifiuti" in sql
    assert "roma_esclusa" in sql
    assert "regime_metodo" in sql
