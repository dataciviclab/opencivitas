# opencivitas_fsc_enti_rso

Anagrafica enti FSC 2025 (`USERNAME -> comune/provincia/regione`) arricchita con il lookup esterno `comuni_master` (snapshot 2026, `dataset-incubator`) per:

- `codice_istat` (6 cifre, nullable)
- `codice_catastale`
- `sigla_provincia`
- `join_comuni_master_ok` / `match_comuni_master`

Il match prova nome normalizzato + provincia, poi il fallback username (sigla provincia + ultime 3 cifre). I comuni non agganciati restano con `codice_istat = NULL` e `join_comuni_master_ok = false`: il codice ISTAT non è una chiave obbligatoria.

Impatto qualitativo su 2025: 6.554/6.557 comuni agganciati; restano fuori `CASTEGNERO`, `LIRIO`, `NANTO` (fusioni/varianti non presenti nello snapshot 2026). L'anagrafica 2026 della fonte esclude Roma ed è quindi peggiore per la copertura storica.

## Dataset

Fonte principale:

- OpenCivitas / Sogei, metadati enti FSC 2025
- portale Liferay OpenCivitas (XLSX diretto, URL con UUID):
   `https://www.opencivitas.it/portale/documents/20118/0/Metadati_Enti_FSC_2025/ce487ca0-53ee-5162-7df9-24307a773af4`
- workbook: `Metadati_Enti_FSC_2025.xlsx`
- sheet: `anagrafica_enti2025`

> Nota: fino a ottobre 2026 la fonte era lo ZIP
> `http://docs.opencivitas.it/Metadati_Enti_FSC_2025_xlsx.zip`. Il dominio
> `docs.opencivitas.it` è stato dismesso; la fonte è migrata al portale.

## Output minimo atteso

- `clean` sul workbook XLSX
- `mart` con una riga per `USERNAME`
- mapping riusabile per il join con `opencivitas-fsc-rso`

## Ruolo nel candidate

- fornire il mapping di base per il join con il source `A`
- evitare che il candidate principale resti bloccato su chiavi tecniche non
  leggibili
