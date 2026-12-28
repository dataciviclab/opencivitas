#!/usr/bin/env python3
"""Scarica e unisce i metadati degli indicatori OpenCivitas per un anno.

Per ogni anno, scarica i file XLSX di metadati per tutti gli ambiti dal portale
Liferay OpenCivitas, legge i fogli 'Indicatori', 'Determinanti' e 'Codici' e
unisce in un unico CSV.

Usage: python preprocess.py <year> <output.csv>
"""

import csv
import math
import sys
import tempfile
import time
from pathlib import Path
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from lab_connectors.http.download import download
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

# Portale Liferay OpenCivitas: XLSX diretti (URL con UUID). Il vecchio dominio
# docs.opencivitas.it è dismesso. Se un run va in 404, recuperare il nuovo URL
# dall'inventario catalog-watch del Source Observatory centrale.
PORTAL_BASE = "https://www.opencivitas.it/portale/documents/20118/0/"

# anno -> {sigla ambito: "nome-file/uuid"}
PORTAL = {
    2017: {
        "AMMIN": "2017_Metadati_Ind_FC40AMMIN_1/7c2e37cf-1c34-3741-3c9a-394253f197bf",
        "ISTRUZ": "2017_Metadati_Ind_FC40ISTRUZ_1/9f6407f1-7201-09a8-ac49-8a2209b4de4d",
        "POLIZIA": "2017_Metadati_Ind_FC40POLIZIA_1/cb8bc303-c8ea-03c6-bdc4-e868ad48a721",
        "RIFIUTI": "2017_Metadati_Ind_FC40RIFIUTI_1/f61d4abd-5d05-62c2-6652-cc5d6d53f82d",
        "SOCNID": "2017_Metadati_Ind_FC40SOCNID_1/1b4c60c2-6aa7-fb15-8ff2-9c2a46200e67",
        "TERRVIAB": "2017_Metadati_Ind_FC40TERRVIAB_1/b56de9a7-b7c1-348b-a200-a6a3bf3b0ae6",
        "TOT": "2017_Metadati_Ind_FC40TOT_1/4cab917e-c680-e8d5-c190-b69f654c57a3",
    },
    2018: {
        "AMMIN": "2018_Metadati_Ind_FC50AMMIN_1/21fe323b-dcda-389f-6579-c0454e06a886",
        "ISTRUZ": "2018_Metadati_Ind_FC50ISTRUZ_1/17aa236c-ad16-6602-2ce9-0a9d0eaa6f78",
        "POLIZIA": "2018_Metadati_Ind_FC50POLIZIA_1/edf62111-02f0-27ce-8809-cc11cfb9b76a",
        "RIFIUTI": "2018_Metadati_Ind_FC50RIFIUTI_1/77eb41df-64b2-9d32-7743-0fd339c2026d",
        "SOCNID": "2018_Metadati_Ind_FC50SOCNID_1/92a144fd-3334-ef4e-cbd0-3c52a6ef5eab",
        "TERRVIAB": "2018_Metadati_Ind_FC50TERRVIAB_1/e7f1492e-ffa8-ab89-8d79-4c1e0dce2300",
        "TOT": "2018_Metadati_Ind_FC50TOT_1/a0deccc1-dd43-9ab2-0500-37c22ef70dc5",
    },
    2019: {
        "AMMIN": "2019_Metadati_Ind_FC60AMMIN_1/776a62dd-f5f1-56b9-d2f6-d9c2ff676e6f",
        "ISTRUZ": "2019_Metadati_Ind_FC60ISTRUZ_1/a3f264d4-72c9-a5c2-ebc0-1c93bc6d38af",
        "POLIZIA": "2019_Metadati_Ind_FC60POLIZIA_1/d69c25b5-43b3-f819-7355-634d9fb0e152",
        "RIFIUTI": "2019_Metadati_Ind_FC60RIFIUTI_1/7f5132dc-903e-892a-a15f-13640f3a4f79",
        "SOCNID": "2019_Metadati_Ind_FC60SOCNID_1/b03709f1-a1d8-c59d-d6e4-726fa85a71df",
        "TERRVIAB": "2019_Metadati_Ind_FC60TERRVIAB_1/4aecb07f-f3c3-3589-eda9-fb519573096e",
        "TOT": "2019_Metadati_Ind_FC60TOT_2/3bcc08fe-b12a-89b9-c562-f623012ce263",
    },
    2021: {
        "AMMIN": "2021_Metadati_Ind_FC70AMMIN_1/535e9b0c-e6e7-90e3-41aa-410ff4882100",
        "ISTRUZ": "2021_Metadati_Ind_FC70ISTRUZ_1/20137e0a-e661-788b-26d4-77dfea52e711",
        "POLIZIA": "2021_Metadati_Ind_FC70POLIZIA_1/8445504c-28b3-99a3-40ba-0cb2bfd40633",
        "RIFIUTI": "2021_Metadati_Ind_FC70RIFIUTI_1/44a87d56-85f0-5892-6ebb-da5315ac0404",
        "SOCNID": "2021_Metadati_Ind_FC70SOCNID_1/bcf24867-6c3a-d78e-2ba9-ef0e0d9e1b67",
        "TERRVIAB": "2021_Metadati_Ind_FC70TERRVIAB_1/0d9c8402-3f90-8639-a60b-56f09ab7c2f1",
        "TOT": "2021_Metadati_Ind_FC70TOT_1/4f13ca9b-ea7f-cc03-1d8b-1eeaf725a948",
    },
    2022: {
        "AMMIN": "2022_Metadati_Ind_FC80AMMIN_1/56e6da9e-7f96-b853-333b-4d6e95aeba40",
        "ISTRUZ": "2022_Metadati_Ind_FC80ISTRUZ_1/4f41d7bd-37bc-4683-dd86-52823ee8bef2",
        "POLIZIA": "2022_Metadati_Ind_FC80POLIZIA_1/99fa2689-b946-11a0-03c5-afb09d8f29b9",
        "RIFIUTI": "2022_Metadati_Ind_FC80RIFIUTI_1/656efe94-0367-0fe3-749a-9f6d73f5918a",
        "SOCNID": "2022_Metadati_Ind_FC80SOCNID_1/cd9ee08a-7a6b-b649-9fdd-321fd951a48a",
        "TERRVIAB": "2022_Metadati_Ind_FC80TERRVIAB_1/ec4634e5-7124-148b-10eb-101576283647",
        "TOT": "2022_Metadati_Ind_FC80TOT_1/a1392bd6-090b-a650-d3f8-f0383869298e",
    },
    2023: {
        "AMMIN": "2023_Metadati_Ind_FC90_AMMINISTR_01_IT.xlsx/9e1fd560-98c5-bad0-2d77-55c8018d8a02",
        "ISTRUZ": "2023_Metadati_Ind_FC90_ISTRUZ_01_IT.xlsx/91050c02-0253-d9fb-781f-6bbca917b68a",
        "POLIZIA": "2023_Metadati_Ind_FC90_POLIZIA_01_IT.xlsx/1fe7b6fb-b7b8-5de6-ef80-cc9eae7b9729",
        "RIFIUTI": "2023_Metadati_Ind_FC90_RIFIUTI_01_IT.xlsx/85afd52b-b9a4-7d5b-465f-9b37a34b79b9",
        "SOCNID": "2023_Metadati_Ind_FC90_SOCNID_01_IT.xlsx/912e9d92-ba06-c82b-e8b5-dee94af57117",
        "TERRVIAB": "2023_Metadati_Ind_FC90_TERR_VIAB_01_IT.xlsx/6feeacb0-d373-0940-f293-91b02bb1963c",
        "TOT": "2023_Metadati_Ind_FC90_TOT_01_IT.xlsx/979ac980-1a35-ca7c-9005-1045b5aebe1e",
    },
}

# Ambiti mancanti nella fonte: (anno, sigla). Non è un errore, il file non è
# pubblicato dal portale. Il metadato 2018 TOT, assente fino a novembre 2026,
# è stato pubblicato dal portale (file 2018_Metadati_Ind_FC50TOT_1.xlsx).
KNOWN_MISSING = set()

# Ambiti
AMBITI = [
    ("AMMIN", "amministrazione"),
    ("ISTRUZ", "istruzione"),
    ("POLIZIA", "polizia_locale"),
    ("RIFIUTI", "rifiuti"),
    ("SOCNID", "sociale_asili_nido"),
    ("TERRVIAB", "viabilita_territorio"),
    ("TOT", "servizi_totali"),
]


class MetadataError(RuntimeError):
    """Errore leggibile nel download o nella lettura di un XLSX di metadati."""


# 2023: colonne in italiano; anni precedenti: prefisso VAR_*.
SHEET_SPECS = [
    {
        "tipo": "IND",
        "sheet_prefixes": ("INDICATORI",),
        "codice": ("VAR_IND_COD", "Codice Indicatore"),
        "descrizione": ("VAR_IND_DES", "Descrizione"),
        "categoria": ("VAR_IND_TIP", "Tipo di indicatore"),
        "funzione": ("VAR_IND_FUNZIONE", "Funzione"),
        "ordine": ("VAR_IND_ORD", "Var Ord"),
    },
    {
        "tipo": "DET",
        "sheet_prefixes": ("DETERMINANTI", "DET_"),
        "codice": ("VAR_DET_COD", "Codice Determinante"),
        "descrizione": ("VAR_DET_DES", "Descrizione"),
        "categoria": ("VAR_DET_CAT_DES", "Categoria"),
        "funzione": ("VAR_DET_FUNZIONE", "Funzione"),
        "ordine": (),
    },
    {
        "tipo": "COD",
        "sheet_prefixes": ("CODICI",),
        "codice": ("CODICE",),
        "descrizione": ("DESCRIZIONE CODICE", "DESCRIZIONE_CODICE"),
        "categoria": (),
        "funzione": ("FUNZIONE",),
        "ordine": (),
    },
]


def _text(value: object) -> str:
    """Converte un valore di cella in stringa, trattando None/NaN come vuoto."""
    if value is None:
        return ""
    if isinstance(value, float):
        if math.isnan(value):
            return ""
        if value.is_integer():
            return str(int(value))
    return str(value).strip()


def _cell(row: dict[str, object], col: str | None) -> str:
    """Legge una cella da una riga normalizzando None/NaN a stringa vuota."""
    if not col:
        return ""
    return _text(row.get(col))


def _pick(columns: list[str], *candidates: str) -> str | None:
    """Trova la prima colonna candidata nella testata del foglio."""
    for candidate in candidates:
        if candidate in columns:
            return candidate
    normalized = {c.upper().replace(" ", "_"): c for c in columns if c}
    for candidate in candidates:
        key = candidate.upper().replace(" ", "_")
        if key in normalized:
            return normalized[key]
    return None


def _find_sheet(sheet_names: list[str], prefixes: tuple[str, ...]) -> str | None:
    for name in sheet_names:
        upper = name.upper()
        if any(upper.startswith(prefix) for prefix in prefixes):
            return name
    return None


def _extract_sheet(sheet, spec, year: int, ambito_nome: str) -> list[dict[str, str]]:
    # I file 2018-2023 dichiarano dimensioni A1:A1: senza reset_dimensions()
    # openpyxl in read_only leggerebbe solo la prima colonna.
    if hasattr(sheet, "reset_dimensions"):
        sheet.reset_dimensions()
    iterator = sheet.iter_rows(values_only=True)
    header_row = next(iterator, None)
    if header_row is None:
        return []

    headers = [_text(v) for v in header_row]
    columns = {
        field: _pick(headers, *spec[field])
        for field in ("codice", "descrizione", "categoria", "funzione", "ordine")
    }
    if not columns["codice"] or not columns["descrizione"]:
        raise MetadataError(
            f"foglio {sheet.title!r} senza colonne codice/descrizione attese "
            f"(intestazioni: {headers})"
        )

    rows = []
    for values in iterator:
        record = dict(zip(headers, values))
        codice = _cell(record, columns["codice"])
        if not codice:
            continue
        # La descrizione può essere assente nella fonte (es. 2023): la teniamo
        # vuota invece di scartare la riga, così codici/tipi restano agganciabili.
        rows.append(
            {
                "codice_indicatore": codice,
                "descrizione": _cell(record, columns["descrizione"]),
                "tipo": spec["tipo"],
                "categoria": _cell(record, columns["categoria"]),
                "funzione": _cell(record, columns["funzione"]),
                "ordine": _cell(record, columns["ordine"]),
                "anno": str(year),
                "ambito": ambito_nome,
            }
        )
    return rows


def extract_workbook(xlsx_path, year: int, ambito_nome: str) -> list[dict[str, str]]:
    """Legge i fogli Indicatori/Determinanti/Codici di un XLSX di metadati."""
    try:
        workbook = load_workbook(xlsx_path, read_only=True, data_only=True)
    except (InvalidFileException, BadZipFile, ParseError, OSError, ValueError, KeyError) as exc:
        raise MetadataError(f"XLSX corrotto o illeggibile ({xlsx_path}): {exc}") from exc

    try:
        rows = []
        for spec in SHEET_SPECS:
            sheet_name = _find_sheet(workbook.sheetnames, spec["sheet_prefixes"])
            if sheet_name is None:
                raise MetadataError(
                    f"foglio {spec['tipo']} mancante (fogli trovati: {workbook.sheetnames})"
                )
            rows.extend(_extract_sheet(workbook[sheet_name], spec, year, ambito_nome))
        return rows
    finally:
        workbook.close()


def _download_with_retry(url: str) -> bytes:
    """Scarica dal portale con retry e backoff (timeout/errori intermittenti)."""
    attempts = 8
    for attempt in range(1, attempts + 1):
        try:
            return download(url, timeout=90, max_retries=1)
        except RuntimeError as exc:
            if attempt == attempts:
                raise RuntimeError(f"{exc} (dopo {attempts} tentativi)") from exc
            delay = min(60, 5 * (2 ** (attempt - 1)))  # 5, 10, 20, 40, 60 secondi
            print(
                f"  RETRY {attempt}/{attempts - 1} {url}: {exc} — attendo {delay}s",
                flush=True,
            )
            time.sleep(delay)
    raise AssertionError("unreachable")


def download_and_read_metadata(url, tmp_dir, ambito_nome, year):
    """Scarica un XLSX diretto dal portale e ne estrae i metadati."""
    xlsx_path = Path(tmp_dir) / "meta.xlsx"
    try:
        data = _download_with_retry(url)
    except RuntimeError as exc:
        raise MetadataError(f"download fallito: {exc}") from exc
    try:
        xlsx_path.write_bytes(data)
    except OSError as exc:
        raise MetadataError(f"scrittura XLSX fallita ({xlsx_path}): {exc}") from exc
    return extract_workbook(xlsx_path, year, ambito_nome)


def main():
    if len(sys.argv) < 3:
        print("Usage: python preprocess.py <year> <output.csv>", file=sys.stderr)
        sys.exit(1)

    year = int(sys.argv[1])
    output_path = Path(sys.argv[2])

    if year not in PORTAL:
        print(f"ERRORE: anno {year} non supportato. Usa: {sorted(PORTAL.keys())}", file=sys.stderr)
        sys.exit(1)

    expected = len(AMBITI) - sum(1 for (y, _s) in KNOWN_MISSING if y == year)

    with tempfile.TemporaryDirectory() as tmp_dir:
        all_rows = []
        total_downloaded = 0

        for sigla, ambito_nome in AMBITI:
            if (year, sigla) in KNOWN_MISSING:
                print(f"  SKIP {sigla} ({ambito_nome}) — non pubblicato dalla fonte", flush=True)
                continue

            url = f"{PORTAL_BASE}{PORTAL[year][sigla]}"
            try:
                rows = download_and_read_metadata(url, tmp_dir, ambito_nome, year)
            except MetadataError as exc:
                print(
                    f"  ERRORE {sigla} ({ambito_nome}): {exc}",
                    file=sys.stderr,
                    flush=True,
                )
                sys.exit(1)

            if rows:
                all_rows.extend(rows)
                total_downloaded += 1
                print(f"  OK {sigla} ({ambito_nome}) — {len(rows)} voci", flush=True)
            else:
                print(f"  SKIP {sigla} ({ambito_nome}) — nessuna voce", flush=True)

        if not all_rows:
            print("ERRORE: nessun metadato scaricato", file=sys.stderr)
            sys.exit(1)

        if total_downloaded < expected:
            print(
                f"ERRORE: solo {total_downloaded}/{expected} ambiti scaricati, "
                f"richiesti tutti e {expected}",
                file=sys.stderr,
            )
            sys.exit(1)

        fieldnames = [
            "codice_indicatore",
            "descrizione",
            "tipo",
            "categoria",
            "funzione",
            "ordine",
            "anno",
            "ambito",
        ]
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
            writer.writeheader()
            writer.writerows(all_rows)

        print(f"Output: {output_path} ({len(all_rows)} righe)", flush=True)


if __name__ == "__main__":
    main()
