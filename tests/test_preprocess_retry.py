"""Test per retry/backoff dei download dal portale nei preprocess e config http_file."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

PREPROCESS = [
    ("datasets/opencivitas-indicatori/preprocess.py", "ind", 90),
    ("datasets/opencivitas-determinanti/preprocess.py", "det", 90),
    ("support/opencivitas-glossario/preprocess.py", "gloss", 90),
]

HTTP_FILE_CONFIGS = [
    "datasets/opencivitas-fsc-rso/dataset.yml",
    "datasets/opencivitas-fprcm/dataset.yml",
    "support/opencivitas-fsc-enti-rso/dataset.yml",
    "support/opencivitas-fprcm-enti/dataset.yml",
]


def _ensure_lab_connectors_stub() -> None:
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


def _load_preprocess(rel: str, name: str):
    _ensure_lab_connectors_stub()
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.pure_unit
@pytest.mark.parametrize(("rel", "name", "expected_timeout"), PREPROCESS)
def test_download_retry_success_after_failures(
    rel: str, name: str, expected_timeout: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    module = _load_preprocess(rel, f"preprocess_{name}")
    calls: list[tuple[str, int, int]] = []
    sleeps: list[float] = []

    def fake_download(url: str, *, timeout: int, max_retries: int) -> bytes:
        calls.append((url, timeout, max_retries))
        if len(calls) < 3:
            raise RuntimeError("timeout simulato")
        return b"contenuto"

    monkeypatch.setattr(module, "download", fake_download)
    monkeypatch.setattr(module.time, "sleep", sleeps.append)

    assert module._download_with_retry("https://example.invalid/file") == b"contenuto"
    assert len(calls) == 3
    assert all(c[1] == expected_timeout and c[2] == 1 for c in calls)
    assert sleeps == [5, 10]


@pytest.mark.pure_unit
def test_download_retry_esaurisce_tentativi(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _load_preprocess("datasets/opencivitas-indicatori/preprocess.py", "preprocess_ind_fail")
    sleeps: list[float] = []

    def always_fail(*args, **kwargs):
        raise RuntimeError("HTTP 403")

    monkeypatch.setattr(module, "download", always_fail)
    monkeypatch.setattr(module.time, "sleep", sleeps.append)

    with pytest.raises(RuntimeError, match="dopo 8 tentativi"):
        module._download_with_retry("https://example.invalid/file")
    assert sleeps == [5, 10, 20, 40, 60, 60, 60]


@pytest.mark.pure_unit
@pytest.mark.parametrize("rel", HTTP_FILE_CONFIGS)
def test_http_file_client_ha_timeout_e_retry(rel: str) -> None:
    config = yaml.safe_load((REPO_ROOT / rel).read_text(encoding="utf-8"))
    client = config["raw"]["sources"][0]["client"]
    assert client["timeout"] == 120
    assert client["retries"] == 8
