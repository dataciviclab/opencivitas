"""Fedeltà RAW → CLEAN per le componenti FSC.

Test di runtime: richiede gli output locali `out/data/raw` e `out/data/clean`
(non presenti in CI, dove il test viene saltato). Verifica che per ogni anno e
ogni componente del RAW il numero di valori non vuoti coincida con il numero di
valori non nulli nella colonna corrispondente del CLEAN.
"""

from __future__ import annotations

import glob
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_ROOT = REPO_ROOT / "out" / "data" / "raw" / "opencivitas_fsc_rso"
CLEAN_ROOT = REPO_ROOT / "out" / "data" / "clean" / "opencivitas_fsc_rso"

COMPONENTS = {
    "ACCANTONAMENTO_FINALE": "accantonamento_finale",
    "CAPACITA_FISCALE": "capacita_fiscale",
    "CONTRIBUTO_PICCOLI_COMUNI": "contributo_piccoli_comuni",
    "CORRETTIVO_449DBIS": "correttivo_449dbis",
    "CORRETTIVO_450": "correttivo_450",
    "DOTAZIONE_FINALE_FSC": "dotazione_finale_fsc",
    "DOTAZIONE_NETTA_FSC": "dotazione_netta_fsc",
    "EFFETTO_PEREQUAZIONE": "effetto_perequazione",
    "FABBISOGNO_STANDARD": "fabbisogno_standard",
    "FONDO_FSC_STANDARD": "fondo_fsc_standard",
    "FONDO_FSC_STORICO": "fondo_fsc_storico",
    "FONDO_PEREQUATIVO": "fondo_perequativo",
    "FONDO_STORICO": "fondo_storico",
    "IMU_STANDARD": "imu_standard",
    "IMU_TASI_STANDARD": "imu_tasi_standard",
    "PERCENTUALE_STANDARD": "percentuale_standard",
    "POPOLAZIONE": "popolazione",
    "QUOTA_DI_ALIMENTAZIONE": "quota_di_alimentazione",
    "RISORSE_AGGIUNTIVE": "risorse_aggiuntive",
    "RISORSE_ASILI_NIDO": "risorse_asili_nido",
    "RISORSE_ASILI_NIDO_FELS": "risorse_asili_nido_fels",
    "RISORSE_SERVIZI_SOCIALI": "risorse_servizi_sociali",
    "RISORSE_SERVIZI_SOCIALI_FELS": "risorse_servizi_sociali_fels",
    "RISORSE_STORICHE_DI_RIFERIMENTO": "risorse_storiche_di_riferimento",
    "RISORSE_TRASPORTO_STUD_DISABILI": "risorse_trasporto_stud_disabili",
    "RISORSE_TRASP_STUD_DISABILI_FELS": "risorse_trasp_stud_disabili_fels",
    "RISTORO_IMU_TASI": "ristoro_imu_tasi",
    "TASI_STANDARD": "tasi_standard",
    "TOTALE_RIDUZIONI_RETTIFICHE": "totale_riduzioni_rettifiche",
    "TOTALE_RISORSE_STORICHE": "totale_risorse_storiche",
    "VARIAZIONE_ANNUALE_FSC": "variazione_annuale_fsc",
    "VARIAZIONE_ANNUALE_FSC_PERC": "variazione_annuale_fsc_perc",
}


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists() or not CLEAN_ROOT.exists(),
    reason="output RAW/CLEAN locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_fsc_clean_componenti_fedeli_al_raw() -> None:
    con = duckdb.connect()
    try:
        for year_dir in sorted(RAW_ROOT.iterdir()):
            if not year_dir.is_dir():
                continue
            raw_files = sorted(year_dir.glob("fsc_*.csv"))
            clean_files = sorted(glob.glob(str(CLEAN_ROOT / year_dir.name / "*.parquet")))
            if not raw_files or not clean_files:
                continue
            raw_path = str(raw_files[0])
            raw_rows = con.execute(
                """
                SELECT trim(upper(column1)) AS componente,
                       count(*) AS n,
                       SUM(
                         TRY_CAST(
                           REPLACE(REPLACE(column2::VARCHAR, '.', ''), ',', '.') AS DOUBLE
                         )
                       ) AS somma
                FROM read_csv_auto(?, header=false, delim=';', all_varchar=true)
                WHERE trim(upper(column0)) <> 'USERNAME'
                  AND trim(coalesce(column2, '')) <> ''
                GROUP BY 1
                """,
                [raw_path],
            ).fetchall()
            raw_counts = {c: (n, s) for c, n, s in raw_rows}
            columns = list(COMPONENTS.values())
            select_list = ", ".join(f"count({column}), SUM({column})" for column in columns)
            clean_stats = con.execute(
                f"SELECT {select_list} FROM read_parquet(?)",
                [clean_files],
            ).fetchone()
            for idx, (component, column) in enumerate(COMPONENTS.items()):
                raw_count, raw_sum = raw_counts.get(component, (0, None))
                clean_count = clean_stats[idx * 2]
                clean_sum = clean_stats[idx * 2 + 1]
                assert raw_count == clean_count, (
                    f"FSC {year_dir.name} {component}: raw non vuoti={raw_count}, "
                    f"clean {column} non nulli={clean_count}"
                )
                if raw_sum is not None and clean_sum is not None:
                    tol = max(0.01, abs(clean_sum) * 1e-9)
                    assert abs(raw_sum - clean_sum) <= tol, (
                        f"FSC {year_dir.name} {component}: somma raw={raw_sum}, "
                        f"clean={clean_sum}"
                    )
    finally:
        con.close()


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists(),
    reason="output RAW locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_fsc_dictionary_anni_raw_coerenti() -> None:
    """Gli anni dichiarati in docs/fsc_components_dictionary.md riflettono il RAW."""
    import re

    doc_years: dict[str, list[int]] = {}
    dictionary = (REPO_ROOT / "docs" / "fsc_components_dictionary.md").read_text(encoding="utf-8")
    for line in dictionary.splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        raw = cells[1].strip("`")
        ycell = cells[7] if len(cells) >= 8 else cells[2]
        doc_years[raw] = [int(y) for y in re.findall(r"\b(20\d{2})\b", ycell)]

    raw_years: dict[str, list[int]] = {}
    con = duckdb.connect()
    try:
        for year_dir in sorted(RAW_ROOT.iterdir()):
            if not year_dir.is_dir():
                continue
            raw_files = sorted(year_dir.glob("fsc_*.csv"))
            if not raw_files:
                continue
            rows = con.execute(
                """
                SELECT DISTINCT trim(upper(column1))
                FROM read_csv_auto(?, header=false, delim=';', all_varchar=true)
                WHERE trim(upper(column0)) <> 'USERNAME'
                  AND trim(coalesce(column2, '')) <> ''
                """,
                [str(raw_files[0])],
            ).fetchall()
            for (component,) in rows:
                if component:
                    raw_years.setdefault(component, []).append(int(year_dir.name))
    finally:
        con.close()

    assert set(doc_years) == set(raw_years)
    for raw, years in raw_years.items():
        assert doc_years[raw] == sorted(years), (
            f"FSC {raw}: dizionario {doc_years[raw]} != RAW {sorted(years)}"
        )
