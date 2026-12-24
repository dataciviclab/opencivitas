"""Fedeltà RAW → CLEAN per le componenti FPRCM.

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
RAW_ROOT = REPO_ROOT / "out" / "data" / "raw" / "opencivitas_fprcm"
CLEAN_ROOT = REPO_ROOT / "out" / "data" / "clean" / "opencivitas_fprcm"

COMPONENTS = {
    "CAPACITA_FISCALI": "capacita_fiscale",
    "COMPENSAZIONE_IPT": "compensazione_ipt",
    "CONCORSO_COMMA_418": "concorso_comma_418",
    "CONCORSO_FINPUBBL_2021": "concorso_finpubbl_2021",
    "CONCORSO_NETTO_FINPUBBL_2021": "concorso_netto_finpubbl_2021",
    "CONCORSO_NETTO_FINPUBBL_RESID": "concorso_netto_finpubbl_resid",
    "CONCORSO_NETTO_FINPUBBL_RIASSEGN": "concorso_netto_finpubbl_riassegn",
    "CONCORSO_NETTO_FINPUBBL_STANDARD": "concorso_netto_finpubbl_standard",
    "CONCORSO_NETTO_FINPUBBL_STORICO": "concorso_netto_finpubbl_storico",
    "CONTRIBUTO_COMMA_439": "contributo_comma_439",
    "CONTRIBUTO_COMMA_754": "contributo_comma_754",
    "CONTRIBUTO_COMMA_838": "contributo_comma_838",
    "CONTRIBUTO_FONDAMENTALI_PROV": "contributo_fondamentali_prov",
    "FABBISOGNI_STANDARD": "fabbisogni_standard",
    "FONDO_SPER_RIEQUILIBRIO_2018": "fondo_sper_riequilibrio_2018",
    "POPOLAZIONE": "popolazione",
    "RIDUZIONE_69MILIONI": "riduzione_69milioni",
    "RISORSE_AGGIUNTIVE": "risorse_aggiuntive",
    "TOTALE_CONTR_FONDI_CORR_2021": "totale_contributi_fondi_correnti",
}


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists() or not CLEAN_ROOT.exists(),
    reason="output RAW/CLEAN locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_fprcm_clean_componenti_fedeli_al_raw() -> None:
    con = duckdb.connect()
    try:
        for year_dir in sorted(RAW_ROOT.iterdir()):
            if not year_dir.is_dir():
                continue
            raw_files = sorted(year_dir.glob("fprcm_*.csv"))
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
                    f"FPRCM {year_dir.name} {component}: raw non vuoti={raw_count}, "
                    f"clean {column} non nulli={clean_count}"
                )
                if raw_sum is not None and clean_sum is not None:
                    tol = max(0.01, abs(clean_sum) * 1e-9)
                    assert abs(raw_sum - clean_sum) <= tol, (
                        f"FPRCM {year_dir.name} {component}: somma raw={raw_sum}, "
                        f"clean={clean_sum}"
                    )
    finally:
        con.close()
