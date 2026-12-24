# Notes

## Tecnico

- source: CSV diretti dal portale Liferay (`http_file`, URL con UUID in dataset.yml)
  - 2022: `2022_FPRCM_2_2023` (modulo 2 correttivo: `POPOLAZIONE_2020` → `POPOLAZIONE`,
    valori identici al modulo 1 — verificato) — usato per coerenza anni successivi
  - 2023: `2023_FPRCM_1_2023`
  - 2024: `2024_FPRCM_01_2024_IT.csv`
  - 2025: `2025_FPRCM_1_2025`
  - 2026: `2026_FPRCM_01_2026_IT.csv`
- UUID negli URL: se Sogei ricarica un file, l'URL cambia — recuperare il nuovo
  dall'inventario catalog-watch (`out/so/inventory.parquet` / `registry/catalog.json`)
- CSV con `;` come delimitatore e `,` come separatore decimale, header variabile
  tra anni (posizionale, come FSC)
- shape long, una riga per componente di calcolo del fondo
- 88 username (86 enti reali + 2 aggregati `ZZ999TIP001/002`) × 19 componenti = 1672 righe/anno, stabili 2022→2026
- source B: anagrafica `Metadati_Enti_FPRCM_2026.xlsx` (support `opencivitas_fprcm_enti`)
- chiave di join comune: `USERNAME`

## Componenti nel clean (pivot)

Il clean espone **tutte le 19 componenti** presenti nel RAW (2022–2026):

| Componente | Colonna clean |
|---|---|
| POPOLAZIONE | `popolazione` |
| CAPACITA_FISCALI | `capacita_fiscale` |
| FABBISOGNI_STANDARD | `fabbisogni_standard` |
| CONTRIBUTO_FONDAMENTALI_PROV | `contributo_fondamentali_prov` |
| TOTALE_CONTR_FONDI_CORR_2021 | `totale_contributi_fondi_correnti` |
| COMPENSAZIONE_IPT | `compensazione_ipt` |
| CONCORSO_COMMA_418 | `concorso_comma_418` |
| CONCORSO_FINPUBBL_2021 | `concorso_finpubbl_2021` |
| CONCORSO_NETTO_FINPUBBL_* | `concorso_netto_finpubbl_*` |
| CONTRIBUTO_COMMA_439 / 754 / 838 | `contributo_comma_439` / `754` / `838` |
| FONDO_SPER_RIEQUILIBRIO_2018 | `fondo_sper_riequilibrio_2018` |
| RIDUZIONE_69MILIONI | `riduzione_69milioni` |
| RISORSE_AGGIUNTIVE | `risorse_aggiuntive` |

Il MART base `mart_compose_province` le espone tutte (più i pro-capite principali,
incluso `totale_contributi_fondi_correnti_procapite`). Gli aggregati `ZZ999TIP001/002`
(CITTÀ METROPOLITANE / PROVINCE) restano nel clean con `livello_ente='aggregato'`
e sono esclusi dai MART (`livello_ente='ente_area_vasta'`).

## Analitico

- FPRCM = Fondo di Solidarietà per Province e Città Metropolitane — gemello
  provinciale del FSC comuni (`opencivitas-fsc-rso`)
- 86 enti RSO (73 province, 10 città metropolitane, 3 province montane);
  Sicilia e Sardegna escluse come nel FSC
- domanda civica: come il fondo ripartisce standard vs capacità fiscale tra le
  province, e quanto pesano i concorsi netti 2021
- anagrafica disgiunta da `opencivitas_fsc_enti_rso` (comuni): stesso formato
  username SIF ma entità diverse, nessuna sovrapposizione

## Cautele

- perimetro solo RSO: non usare "tutte le province italiane"
- il dizionario ufficiale delle componenti è `2026_Metadati_FPRCM_01_2026_IT.xlsx` (22 righe: 19 componenti + 3 gruppi, con formula e descrizione); importato in `docs/fprcm_components_dictionary.md` (copertura 19/19). Le formule sono quelle del metadato 2026: i nomi sono stabili 2022–2026, ma verificare eventuali differenze di formula negli anni precedenti se usate per analisi normative.
- 2019 gap del FSC non si applica qui: la serie FPRCM parte dal 2022 senza buchi
