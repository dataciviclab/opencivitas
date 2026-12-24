# opencivitas-determinanti — Note

## Root cause fixate

1. **`F_POP_C` NON èla popolazione** — èun indice demografico (~54). La popolazione reale si calcola da `spesa_standard / spesa_standard_procapite`
2. **`provincia` ècodice ISTAT** (es. "100"=FI) — il RDF non ha i nomi delle province
3. **Formato decimale misto** — i valori con virgola sono normalizzati a punto nel preprocess.py
4. **`normalize_italian_number`** trattava il punto come separatore migliaia → usare `TRY_CAST` diretto dopo normalizzazione

## Origine

Fonte: [OpenCivitas](https://www.opencivitas.it/) (ANCI/Sogei/SOSE).
File RDF XML dal portale open data — non i CSV indicatori (EAV).

## Cosa contiene

Il file RDF del TOT (servizi totali aggregati) contiene per ogni comune:

| Categoria | Colonne | Descrizione |
|-----------|---------|-------------|
| **Spesa standard** | `FST_RIPROPORZIONATO_BI` / `_PROAB` | Quanto il comune dovrebbe spendere (€ totale / € per abitante) |
| **Spesa storica** | `SPESA_STORICA` / `_PROAB` | Quanto il comune ha speso realmente |
| **Performance** | `POSIZIONE_OUTPUT_PERC_TOT` / `_SPESA_PERC_TOT` | Livello servizi e spesa (0-10) |
| **Coordinate** | `COORD_OUT` / `COORD_SPESA` | Posizionamento performance (-5 a +5) |
| **Quadrant** | `FL_SPESA_PIU_OUT_PIU` / etc. | Quale quadrante (4 quadranti performance) |
| **Costo lavoro** | `COSTO_LAVORO_PROAB`, `DIPENDENTI_X1000AB` | Costo lavoro e dipendenti |
| **Determinanti** | `F_POP_C`, `F_DENSITA_MEAN`, etc. | Variabili che determinano il fabbisogno |

## Differenza dai CSV indicatori

| | CSV Indicatori (EAV) | RDF Determinanti (wide) |
|--|---------------------|------------------------|
| Formato | USERNAME;indicatore;valore | Wide: una riga per comune, N colonne |
| Contenuto | Valori grezzi degli indicatori | **Spesa standard, spesa storica, performance scores, determinanti** |
| Copertura | 7 ambiti + TOT | Solo TOT (aggregato) |
| Utilità | Monitoraggio singolo indicatore | **Benchmarking**: confronto standard vs storico |

## Pipeline

```
preprocess.py {year} raw_input.csv
  → scarica il RDF TOT dal portale, parse XML <vi:rig>, converte in CSV wide

clean.sql
  → tipizza e normalizza tutte le variabili RAW (143 colonne clean: 26 storiche rinominate + raw in minuscolo + geografia)
  → LEFT JOIN enti su username (denominazione, provincia, regione)
  → calcola rapporto_standard_storico

mart_determinanti.sql
  → aggiunge fascia_popolazione (5 classi)
  → etichetta quadrante (spesa_su/su, spesa_su/giu, etc.)
```

> **Estensione 2026-12-24:** `preprocess.py` emette uno schema canonico di 131
> colonne RAW in tutti gli anni (vuote dove la variabile non esiste nell'anno) e
> `clean.sql` le espone tutte (il MART resta selettivo sulle metriche di analisi).
> Nomi, tipi e anni di disponibilità sono in `docs/determinanti_raw_columns.md`.

## Anni disponibili

| Anno | Righe RDF | Colonne CSV | Note |
|------|-----------|-------------|------|
| 2017 | 6.657 | 91 | Aggiunte determinanti |
| 2018 | 6.636 | 91 | |
| 2019 | 6.597 | 90 | |
| 2020 | — | — | Non disponibile (salto) |
| 2021 | 6.595 | 83 | |
| 2022 | 6.587 | 95 | RDF corretto dal MEF (dic 2026) |
| 2023 | 6.587 | 95 | Ultimo anno disponibile |

> 2015-2016 fuori copertura: il portale Liferay (unica fonte, `docs.opencivitas.it`
> dismesso) parte dal 2017.
>
> "Righe RDF" = righe `<vi:rig>` nel file: includono 30 righe aggregate
> (nazionale, regioni, aree), quindi il mart tiene ~30 comuni in meno (6.557
> nel 2022). "Colonne CSV" = colonne del `raw_input.csv` prodotto da
> `preprocess.py` prima dell'estensione del 24/12/2026, non gli attributi del file: al netto dei campi junk
> (`ccc`, `cic`, `cd`, `pic`, `pd`, `ric`, `rd`), delle colonne rinominate su
> un unico nome (`DIPENDENTI_X1000AB`) e di quelle interamente vuote. Il RDF
> 2022 corretto ha 103 attributi → 95 colonne CSV (il vecchio 84 → 83).

## Fix fonte 2022 (2026-12-04)

Il MEF/RGS ha pubblicato il RDF 2022 corretto dopo la segnalazione
`data-advocacy#27` (`opencivitas#16`). Il file è **nuovo**, non sostitutivo:

| | vecchio | nuovo |
|---|---|---|
| File | `2022_FC80TOT_2.rdf` | `2022_FC80_TOT_2022_02_1_IT.rdf` |
| Byte | 18.853.242 | 21.708.648 |
| md5 | `2744645f…f0db` | `155ede2f…0d0d` |
| XML | invalido (`mismatched tag`, riga 6790) | valido |

Confronto misurato in sessione (parse con `preprocess.py`, poi clean/mart):

| Layer | vecchio | nuovo | differenza |
|-------|---------|-------|-----------|
| Raw | 6.585 righe, 83 colonne | 6.587 righe, 95 colonne | +2 comuni, +12 colonne |
| Clean | 6.585 righe | 6.587 righe | schema identico |
| Mart | 6.555 comuni | 6.557 comuni | +2 comuni |

- **Valori identici**: sui 6.482 `username` comuni alle due versioni (clean) e
  6.452 nel mart, 0 differenze di valore. Non è un dataset diverso, è lo stesso
  dato.
- **+2 comuni**: `AL001SIF11BR` (Acqui Terme) e `AL002SIF11BS` (Albera Ligure),
  entrambi in provincia di Alessandria, con metriche valorizzate.
- **103 `usr` corretti**: il vecchio RDF aveva username mutilati (prefisso
  provincia e/o suffisso mancanti, es. `RE021SIF11` invece di `RE021SIF11NA`).
  91 coincidono per comune/provincia con la riga vecchia e hanno gli stessi
  valori; 12 non agganciavano l'anagrafica (`comune` NULL) e ora sì →
  `join_enti_ok` passa da 6.543/6.555 a 6.557/6.557.
- **+12 colonne** (`USERNAME`, `ENTE`, codici e nomi ISTAT di comune/provincia/
  regione, `ANNO_INIZIO`/`ANNO_FINE`, `CODICE_MINISTERO_INTERNO`,
  `TIPOLOGIA_ENTE`): attributi nuovi nel file, portati nel CSV da
  `preprocess.py`; `clean.sql` seleziona colonne esplicite, quindi vengono
  scartati e non toccano il mart.
- **Differenza residua, innocua**: in `SERV_NO_VALUT_OUT_TOT` (823 righe) e
  `SERV_NO_VALUT_SPESA_TOT` (82) il vecchio fallback regex conservava i tab
  dentro il valore, il parser XML li normalizza a spazio. Colonne non usate a
  valle.
- Il fallback regex di `_iter_rig_attrs` resta come rete di sicurezza, ma per il
  2022 non serve più.

> Totale spesa standard 2022: 38.780.765.265 € (vecchio) → 38.795.201.076 €
> (nuovo). La differenza (+14.435.811 €) è esattamente la somma dei 2 comuni
> aggiunti (Acqui Terme 13.991.280 € + Albera Ligure 444.531 €).

## Colonne chiave stabili (presenti in tutti gli anni)

Le 18 colonne spesa/performance sono garantite in tutti i 6 anni:
`SPESA_STORICA`, `SPESA_STORICA_PROAB`, `FST_RIPROPORZIONATO_BI`,
`FST_RIPROPORZIONATO_BI_PROAB`, `POSIZIONE_OUTPUT_PERC_TOT`,
`POSIZIONE_SPESA_PERC_TOT`, `COORD_OUT`, `COORD_SPESA`,
`DIPENDENTI_X1000AB`, `COSTO_LAVORO_PROAB`, ecc.

Le determinanti (F_*) variano tra anni per cambiamenti metodologici.

## Perimetro

- Solo RSO (~6.500-6.700 comuni)
- Sicilia e Sardegna escluse
- Il numero di comuni varia ~±8 tra anni

## Geografia e territorio

- righe aggregate (regioni, ITALIA, aree `ZZ999*`) marchiate nel clean con
  `livello_territoriale`, **escluse dal mart** (`= 'comune'`)
- **username troncati nella fonte**: il RDF omette il prefisso provincia per
  92 comuni/anno (es. `049SIF11OP` invece di `NA049SIF11OP`). Il clean li
  recupera con una chiave normalizzata (fallback, usata solo se non ambigua):
  nel 2023 i comuni non agganciati passano da 103 a 12
- **eccezione 2022**: il RDF corretto ha tutti gli username col prefisso
  (0 troncati, verificato) → `username` non è una chiave stabile tra anni per
  quei 92-103 comuni (`NA049SIF11OP` nel 2022, `049SIF11OP` negli altri):
  un join cross-anno su `username` li perde tutti, mentre il join su
  `comune`/`provincia` (o via anagrafica enti) funziona. Effetto collaterale
  positivo: il join della dashboard determinanti↔FSC sul 2022 passa dal 98,4%
  al 99,9% (6.447 → 6.551 righe agganciate)
- comuni fuori anagrafica (fusioni/abolizioni) restano con `join_enti_ok=false`

## Placeholder toolkit

- `{root}` → output root
- `{year}` → anno corrente
- `{support.opencivitas_fsc_enti_rso.mart}` → mart anagrafica enti
