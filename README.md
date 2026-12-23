# OpenCivitas Intelligence — FSC e servizi dei comuni italiani, aperti e interrogabili

OpenCivitas Intelligence incrocia i dati della finanza comunale (FSC — Fondo di Solidarietà Comunale) con gli indicatori di servizio dei comuni italiani. I dati sono aperti, interrogabili e accompagnati da un brief e da una nota metodologica.

## Brief 2023

**Risorse e servizi nei comuni italiani: dove si concentrano i divari?** — [Leggi il brief](docs/brief-2023.md) · [Nota metodologica](docs/nota-metodologica-brief-2023.md)

Il brief analizza i **6.553 comuni** delle 15 Regioni a Statuto Ordinario (RSO) con dati FSC e geografia nel 2023. Mostra tre risultati:

- la misura scelta cambia il racconto delle risorse: il FSC pro capite può essere rapporto tra totali, media comunale o mediana comunale, e i tre numeri possono divergere molto;
- raccolta differenziata, spazi scolastici e servizi sociali disegnano mappe territoriali diverse;
- la relazione tra risorse e servizi, a livello comunale, è debole: il brief è descrittivo e non produce classifiche di efficienza.

## Cosa contiene

| | |
|---|---|
| **Comuni coperti** | 6.553 comuni RSO nel perimetro del brief 2023 (clean FSC/indicatori) |
| **Periodo finanza** | 2017 — 2026 (2019 assente; 2026 separato per l’esclusione di Roma Capitale dal riparto standard) |
| **Periodo indicatori** | 2017 — 2023 (2020 assente) |
| **Ambiti indicatori** | 7 (Rifiuti, Istruzione, Sociale, Viabilità, Amministrazione, ...) |
| **Dataset** | 4 principali + 3 support; 16 mart |
| **Fonti** | OpenCivitas / Sogei |

## Esempi di domande

- **Quanto FSC pro capite ricevono i comuni? E cambia se guardi il rapporto tra totali, la media o la mediana?**
- **Quali comuni sono contribuenti netti e quali beneficiari della perequazione?**
- **Come cambiano nel tempo raccolta differenziata, spazi scolastici e servizi sociali?**
- **Esiste una relazione tra risorse e servizi? Il brief mostra che a livello comunale è debole; non è un giudizio di efficienza.**
- **Il fondo perequativo compensa davvero le disuguaglianze territoriali?**

## Tre modi per accedere ai dati

### 1. Via MCP del Lab (`dataciviclab`)

I dataset pubblicati si interrogano con il server MCP `dataciviclab`
([dcl-mcp](https://github.com/dataciviclab/dcl-mcp)):

```python
find("<tema>")                          # trova dataset e slug
explore("opencivitas_fsc_rso")          # colonne, anni, marts, gcs_path
gcs_query("opencivitas_fsc_rso", "SELECT count(*) FROM _data")
```

`_data` è il parquet clean del dataset; per i mart aggiungi `layer="mart"`.

### 2. Via DuckDB diretto

```python
import duckdb
duckdb.sql("""
    SELECT comune, capacita_fiscale_procapite
    FROM read_parquet('gs://dataciviclab-clean/opencivitas/opencivitas_fsc_rso/*_clean.parquet')
    WHERE anno = 2023
    ORDER BY capacita_fiscale_procapite DESC
""").show()
```

### 3. Via download parquet

Bucket pubblici:
- Clean: `gs://dataciviclab-clean/opencivitas/`
- Mart: `gs://dataciviclab-mart/opencivitas/`

## Dashboard

Una dashboard Streamlit è inclusa nel repo per esplorare i dati interattivamente:

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

Pagine: Mappa Italia, Profilo Comune, Classifiche, Trend, Indicatori, SQL Explorer.

## Documentazione

- [Brief 2023](docs/brief-2023.md)
- [Nota metodologica del brief 2023](docs/nota-metodologica-brief-2023.md)
- [Dizionario dati](docs/data_dictionary.md)
- [Decisioni tecniche](docs/decisions.md)
- [Fonti](docs/sources.md)
- Query di riproduzione del brief: `docs/scripts/brief-2023-probe.py`

## Partecipa

- **Hai una domanda sui dati o un caso concreto da segnalare?** Partecipa alla [Discussione pubblica del brief](https://github.com/orgs/dataciviclab/discussions/471).
- **Vuoi contribuire al Lab?** Vedi [come contribuire](https://github.com/dataciviclab/dataciviclab/blob/main/docs/come-contribuire.md).

Questo progetto fa parte di [DataCivicLab](https://github.com/dataciviclab).
