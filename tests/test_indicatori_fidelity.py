"""Fedeltà RAW → CLEAN per gli indicatori.

Richiede gli output locali (saltato in CI). Verifica che il CLEAN conservi
tutte le righe del RAW, con stato_valore coerente e senza perdere i valori
vuoti/testuali che prima venivano scartati.
"""

from __future__ import annotations

import glob
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_ROOT = REPO_ROOT / "out" / "data" / "raw" / "opencivitas_indicatori"
CLEAN_ROOT = REPO_ROOT / "out" / "data" / "clean" / "opencivitas_indicatori"


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists() or not CLEAN_ROOT.exists(),
    reason="output RAW/CLEAN locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_indicatori_clean_conserva_tutte_le_righe_e_stato_valore() -> None:
    con = duckdb.connect()
    try:
        for year_dir in sorted(RAW_ROOT.iterdir()):
            if not year_dir.is_dir():
                continue
            raw_files = sorted(year_dir.glob("raw_input.csv"))
            clean_files = sorted(glob.glob(str(CLEAN_ROOT / year_dir.name / "*.parquet")))
            if not raw_files or not clean_files:
                continue
            raw_path = str(raw_files[0])
            raw_total, raw_blank, raw_sum = con.execute(
                """
                SELECT count(*),
                       count(*) FILTER (WHERE trim(coalesce(valore, '')) = ''),
                       SUM(
                         CASE
                           WHEN trim(coalesce(valore, '')) = '' THEN NULL
                           WHEN contains(valore, ',') THEN TRY_CAST(
                             REPLACE(REPLACE(valore::VARCHAR, '.', ''), ',', '.') AS DOUBLE
                           )
                           ELSE TRY_CAST(valore AS DOUBLE)
                         END
                       )
                FROM read_csv_auto(?, header=true, delim=';', all_varchar=true)
                WHERE trim(coalesce(username, '')) <> ''
                  AND trim(coalesce(indicatore, '')) <> ''
                """,
                [raw_path],
            ).fetchone()
            stats = con.execute(
                """
                SELECT count(*),
                       count(*) FILTER (WHERE stato_valore = 'numerico'),
                       count(*) FILTER (WHERE stato_valore = 'vuoto'),
                       count(*) FILTER (WHERE stato_valore = 'testo'),
                       count(*) FILTER (WHERE stato_valore IS NULL),
                       count(*) FILTER (
                         WHERE (valore_num IS NOT NULL) <> (stato_valore = 'numerico')
                       ),
                       SUM(valore_num)
                FROM read_parquet(?)
                """,
                [clean_files],
            ).fetchone()
            clean_total, n_num, n_vuoto, n_testo, n_null_stato, n_bad, clean_sum = stats
            assert clean_total == raw_total, (
                f"IND {year_dir.name}: raw={raw_total}, clean={clean_total}"
            )
            assert n_null_stato == 0 and n_bad == 0
            assert n_num + n_vuoto + n_testo == clean_total
            assert n_vuoto == raw_blank, (
                f"IND {year_dir.name}: raw vuoti={raw_blank}, clean vuoto={n_vuoto}"
            )
            assert n_num + n_testo == raw_total - raw_blank
            if raw_sum is not None and clean_sum is not None:
                tol = max(0.01, abs(clean_sum) * 1e-9)
                assert abs(raw_sum - clean_sum) <= tol, (
                    f"IND {year_dir.name}: somma raw={raw_sum}, clean={clean_sum}"
                )
    finally:
        con.close()
