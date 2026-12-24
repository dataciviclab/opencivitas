"""Fedeltà RAW → CLEAN per le variabili Determinanti.

Richiede gli output locali `out/data/raw` e `out/data/clean` (saltato in CI).
Per ogni anno confronta il numero di valori non vuoti nel RAW con il numero di
valori non nulli nella colonna CLEAN corrispondente, per tutte le variabili
esposte (129 colonne raw; `usr` → `username_fonte`, `USERNAME` duplicato).
"""

from __future__ import annotations

import glob
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_ROOT = REPO_ROOT / "out" / "data" / "raw" / "opencivitas_determinanti"
CLEAN_ROOT = REPO_ROOT / "out" / "data" / "clean" / "opencivitas_determinanti"

EXISTING = {
    "FST_RIPROPORZIONATO_BI": "spesa_standard",
    "FST_RIPROPORZIONATO_BI_PROAB": "spesa_standard_procapite",
    "SPESA_STORICA": "spesa_storica",
    "SPESA_STORICA_PROAB": "spesa_storica_procapite",
    "POSIZIONE_OUTPUT_PERC_TOT": "livello_servizi",
    "POSIZIONE_SPESA_PERC_TOT": "livello_spesa",
    "COORD_OUT": "coord_servizi",
    "COORD_SPESA": "coord_spesa",
    "FL_SPESA_PIU_OUT_PIU": "flag_spesa_su_servizi_su",
    "FL_SPESA_PIU_OUT_MENO": "flag_spesa_su_servizi_giu",
    "FL_SPESA_MENO_OUT_MENO": "flag_spesa_giu_servizi_giu",
    "FL_SPESA_MENO_OUT_PIU": "flag_spesa_giu_servizi_su",
    "FL_NO_VALUTABILE": "flag_non_valutabile",
    "COSTO_LAVORO_PROAB": "costo_lavoro_procapite",
    "DIPENDENTI_X1000AB": "dipendenti_x1000ab",
    "DIFF_OUT_PERC_TOT": "diff_servizi_pct",
    "F_POP_C": "det_popolazione",
    "F_DENSITA_MEAN": "det_densita",
    "F_INCID_OLTRE_75_MEAN": "det_ultra_75",
    "F_INCID_POP_STRA_MEAN": "det_pop_straniera",
    "F_INCID_15_64_MEAN": "det_pop_15_64",
    "F_INCID_65_74_MEAN": "det_pop_65_74",
    "F_DEPRIVAZIONE_MEAN": "det_deprivazione",
    "F_DIFF_PENDOLARI_N_P": "det_pendolari",
    "F_IMMOBILI_TOTALI_P": "det_immobili",
    "F_CONTESTO": "det_fattore_contesto",
}

SPECIAL = {
    "ENTE": "ente_fonte",
    "TIPOLOGIA_ENTE": "tipologia_ente_fonte",
    "PROVINCIA_DES": "provincia_fonte_des",
    "PROVINCIA_ISTAT_COD": "provincia_istat_cod_fonte",
    "REGIONE_DES": "regione_fonte_des",
    "REGIONE_ISTAT_COD": "regione_istat_cod_fonte",
    "COMUNE_ISTAT_COD": "comune_istat_cod_fonte",
    "COMUNE_CATASTO_COD": "comune_catasto_cod_fonte",
    "CODICE_MINISTERO_INTERNO": "codice_ministero_interno",
    "ANNO_INIZIO": "anno_inizio",
    "ANNO_FINE": "anno_fine",
}


def clean_column(raw: str) -> str:
    if raw == "usr":
        return "username_fonte"
    return EXISTING.get(raw, SPECIAL.get(raw, raw.lower()))


STRING_CLEAN = {
    "username_fonte",
    "ente_fonte",
    "tipologia_ente_fonte",
    "provincia_fonte_des",
    "provincia_istat_cod_fonte",
    "regione_fonte_des",
    "regione_istat_cod_fonte",
    "comune_istat_cod_fonte",
    "comune_catasto_cod_fonte",
    "descr_non_valutabile_out_tot",
    "descr_non_valutabile_spesa_tot",
    "serv_no_valut_out_tot",
    "serv_no_valut_spesa_tot",
}


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists() or not CLEAN_ROOT.exists(),
    reason="output RAW/CLEAN locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_determinanti_clean_variabili_fedeli_al_raw() -> None:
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
            raw_cols = [r[0] for r in con.execute(
                "SELECT * FROM read_csv_auto(?, header=true, delim=';', all_varchar=true) LIMIT 0",
                [raw_path],
            ).description]
            raw_cols = [c for c in raw_cols if c != "USERNAME"]
            mapping = {raw: clean_column(raw) for raw in raw_cols}
            clean_cols_used = list(mapping.values())
            clean_cols_schema = {r[0] for r in con.execute(
                "SELECT * FROM read_parquet(?) LIMIT 0", [clean_files]
            ).description}
            for raw, col in mapping.items():
                assert col in clean_cols_schema, f"{year_dir.name}: clean manca {col} (raw {raw})"

            raw_select = []
            for raw in raw_cols:
                col = mapping[raw]
                cnt = f"count(*) FILTER (WHERE trim(coalesce(\"{raw}\", '')) <> '')"
                if col in STRING_CLEAN:
                    raw_select.append(f"{cnt} AS \"{raw}\"")
                    raw_select.append(f"NULL::DOUBLE AS \"{raw}__sum\"")
                else:
                    raw_select.append(f"{cnt} AS \"{raw}\"")
                    raw_select.append(
                        f"SUM(TRY_CAST(\"{raw}\" AS DOUBLE)) AS \"{raw}__sum\""
                    )
            raw_vals = con.execute(
                f"SELECT {', '.join(raw_select)} FROM read_csv_auto(?, header=true, delim=';', all_varchar=true)",
                [raw_path],
            ).fetchone()
            raw_counts = {raw: raw_vals[i * 2] for i, raw in enumerate(raw_cols)}
            raw_sums = {raw: raw_vals[i * 2 + 1] for i, raw in enumerate(raw_cols)}

            clean_select = []
            for raw in raw_cols:
                col = mapping[raw]
                clean_select.append(f"count({col})")
                clean_select.append("NULL::DOUBLE" if col in STRING_CLEAN else f"SUM({col})")
            clean_vals = con.execute(
                f"SELECT {', '.join(clean_select)} FROM read_parquet(?)", [clean_files]
            ).fetchone()
            for i, raw in enumerate(raw_cols):
                col = mapping[raw]
                clean_count = clean_vals[i * 2]
                clean_sum = clean_vals[i * 2 + 1]
                assert raw_counts[raw] == clean_count, (
                    f"DET {year_dir.name} {raw}->{col}: raw non vuoti={raw_counts[raw]}, "
                    f"clean non nulli={clean_count}"
                )
                if raw_sums[raw] is not None and clean_sum is not None:
                    tol = max(0.01, abs(clean_sum) * 1e-9)
                    assert abs(raw_sums[raw] - clean_sum) <= tol, (
                        f"DET {year_dir.name} {raw}->{col}: somma raw={raw_sums[raw]}, "
                        f"clean={clean_sum}"
                    )
    finally:
        con.close()


@pytest.mark.contract
@pytest.mark.skipif(
    not RAW_ROOT.exists(),
    reason="output RAW locali assenti (test di fedeltà eseguito solo in locale)",
)
def test_determinanti_dictionary_anni_raw_coerenti() -> None:
    """Gli anni dichiarati nel dizionario RAW corrispondono ai valori non vuoti."""
    import re

    doc_years: dict[str, list[int]] = {}
    dictionary = (REPO_ROOT / "docs" / "determinanti_raw_columns.md").read_text(encoding="utf-8")
    for line in dictionary.splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        raw = cells[0].strip("`")
        doc_years[raw] = sorted(int(y) for y in re.findall(r"\b(20\d{2})\b", cells[3]))

    raw_years: dict[str, list[int]] = {raw: [] for raw in doc_years}
    con = duckdb.connect()
    try:
        for year_dir in sorted(RAW_ROOT.iterdir()):
            if not year_dir.is_dir():
                continue
            raw_files = sorted(year_dir.glob("raw_input.csv"))
            if not raw_files:
                continue
            raw_path = str(raw_files[0])
            cols = [
                r[0]
                for r in con.execute(
                    "SELECT * FROM read_csv_auto(?, header=true, delim=';', all_varchar=true) LIMIT 0",
                    [raw_path],
                ).description
            ]
            by_upper = {c.upper(): c for c in cols}
            keys = []
            select = []
            for raw in doc_years:
                col = by_upper.get(raw.upper())
                if col:
                    keys.append(raw)
                    select.append(
                        f"count(*) FILTER (WHERE trim(coalesce(\"{col}\", '')) <> '')"
                    )
            counts = con.execute(
                f"SELECT {', '.join(select)} FROM read_csv_auto(?, header=true, delim=';', all_varchar=true)",
                [raw_path],
            ).fetchone()
            for raw, n in zip(keys, counts):
                if n:
                    raw_years[raw].append(int(year_dir.name))
    finally:
        con.close()

    assert doc_years == {raw: sorted(years) for raw, years in raw_years.items()}
