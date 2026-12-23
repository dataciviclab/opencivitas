"""Test unitari per l'estrazione fogli di opencivitas-glossario/preprocess.py."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest
from openpyxl import Workbook

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "support" / "opencivitas-glossario" / "preprocess.py"


def _ensure_lab_connectors_stub() -> None:
    """Nel job CI `dev` non installa lab-connectors: basta uno stub per i test puri."""
    try:
        import lab_connectors.http.download  # noqa: F401
        return
    except ModuleNotFoundError:
        pass

    lab = types.ModuleType("lab_connectors")
    http = types.ModuleType("lab_connectors.http")
    download_mod = types.ModuleType("lab_connectors.http.download")

    def _unavailable(*args, **kwargs):
        raise RuntimeError("lab_connectors non disponibile nei test unitari")

    download_mod.download = _unavailable
    lab.http = http
    http.download = download_mod
    sys.modules.setdefault("lab_connectors", lab)
    sys.modules.setdefault("lab_connectors.http", http)
    sys.modules.setdefault("lab_connectors.http.download", download_mod)


def _load_module():
    _ensure_lab_connectors_stub()
    spec = importlib.util.spec_from_file_location(
        "opencivitas_glossario_preprocess", MODULE_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gprep = _load_module()


@pytest.mark.pure_unit
def test_cell_normalizza_none_e_nan() -> None:
    assert gprep._cell({"x": None}, "x") == ""
    assert gprep._cell({"x": float("nan")}, "x") == ""
    assert gprep._cell({"x": "  testo  "}, "x") == "testo"
    assert gprep._cell({"x": 7.0}, "x") == "7"
    assert gprep._cell({}, None) == ""
    assert gprep._cell({}, "assente") == ""


@pytest.mark.pure_unit
def test_extract_workbook_2023_e_nan(tmp_path: Path) -> None:
    workbook = Workbook()
    ind = workbook.active
    ind.title = "Indicatori_FC90_TEST"
    ind.append(
        ["Codice Indicatore", "Descrizione", "Tipo di indicatore", "Funzione", "Var Ord"]
    )
    ind.append(["IND1", "Descrizione 1", "LQP", "AMMINISTRAZIONE", 7])
    ind.append(["IND2", None, "LQP", "AMMINISTRAZIONE", 8])
    ind.append([None, "Senza codice", "LQP", "AMMINISTRAZIONE", 9])

    det = workbook.create_sheet("Det_FC90_TEST")
    det.append(["Codice Determinante", "Descrizione", "Categoria", "Funzione"])
    det.append(["DET1", "Determinante 1", None, "AMMINISTRAZIONE"])

    cod = workbook.create_sheet("Codici_FC90_TEST")
    cod.append(["CODICE", "DESCRIZIONE CODICE", "FUNZIONE"])
    cod.append(["C1", "Codice anomalia", None])

    path = tmp_path / "meta_2023.xlsx"
    workbook.save(path)

    rows = gprep.extract_workbook(path, 2023, "amministrazione")
    assert [r["codice_indicatore"] for r in rows] == ["IND1", "IND2", "DET1", "C1"]
    assert [r["tipo"] for r in rows] == ["IND", "IND", "DET", "COD"]
    assert rows[0]["ordine"] == "7"
    assert rows[1]["descrizione"] == ""
    assert rows[1]["ordine"] == "8"
    assert rows[2]["categoria"] == ""
    assert rows[3]["funzione"] == ""
    assert all(str(v).strip().lower() != "nan" for r in rows for v in r.values())


@pytest.mark.pure_unit
def test_extract_workbook_2017_header_legacy(tmp_path: Path) -> None:
    workbook = Workbook()
    ind = workbook.active
    ind.title = "Indicatori_FC40TEST"
    ind.append(["VAR_IND_COD", "VAR_IND_DES", "VAR_IND_TIP", "VAR_IND_FUNZIONE", "VAR_IND_ORD"])
    ind.append(["IND1", "Descrizione 1", "FS", "AMMINISTRAZIONE", None])

    det = workbook.create_sheet("Determinanti_FC40TEST")
    det.append(["VAR_DET_COD", "VAR_DET_DES", "VAR_DET_FUNZIONE"])
    det.append(["DET1", "Determinante 1", "AMMINISTRAZIONE"])

    cod = workbook.create_sheet("Codici_FC40TEST")
    cod.append(["CODICE", "DESCRIZIONE CODICE", "FUNZIONE"])
    cod.append(["C1", "Codice anomalia", None])

    path = tmp_path / "meta_2017.xlsx"
    workbook.save(path)

    rows = gprep.extract_workbook(path, 2017, "amministrazione")
    assert [r["codice_indicatore"] for r in rows] == ["IND1", "DET1", "C1"]
    assert rows[0]["categoria"] == "FS"
    assert rows[0]["ordine"] == ""
    assert rows[1]["categoria"] == ""


@pytest.mark.pure_unit
def test_extract_workbook_corrotto_solleva(tmp_path: Path) -> None:
    bad = tmp_path / "rotto.xlsx"
    bad.write_bytes(b"not an xlsx")
    with pytest.raises(gprep.MetadataError, match="XLSX"):
        gprep.extract_workbook(bad, 2023, "amministrazione")


@pytest.mark.pure_unit
def test_extract_workbook_foglio_mancante_solleva(tmp_path: Path) -> None:
    workbook = Workbook()
    workbook.active.title = "Altro"
    path = tmp_path / "senza_fogli.xlsx"
    workbook.save(path)
    with pytest.raises(gprep.MetadataError, match="foglio"):
        gprep.extract_workbook(path, 2023, "amministrazione")


@pytest.mark.pure_unit
def test_download_fallito_solleva(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _fail(*args, **kwargs):
        raise RuntimeError("HTTP 404")

    sleeps: list[float] = []
    monkeypatch.setattr(gprep, "download", _fail)
    monkeypatch.setattr(gprep.time, "sleep", sleeps.append)
    with pytest.raises(gprep.MetadataError, match="download"):
        gprep.download_and_read_metadata(
            "https://example.invalid/meta.xlsx", tmp_path, "amministrazione", 2023
        )
    assert sleeps == [5, 10, 20, 40, 60, 60, 60]
