# FPRCM — Dizionario ufficiale delle componenti esposte nel CLEAN

Fonte: `_local/dossiers/opencivitas/fonti/2026_Metadati_FPRCM_01_2026_IT.xlsx` (file ufficiale OpenCivitas `2026_Metadati_FPRCM_01_2026_IT.xlsx`, foglio `FPRCM_2026`).
File ufficiale: 22 righe = 19 componenti + 3 righe di gruppo (`CONTR_FONDI_CORR`, `CONC_FIN_PUBBL`, `RIP_FPRCM`), escluse dalla tabella componenti.

Copertura: **19/19 componenti** presenti nel RAW 2022–2026 hanno descrizione, formula e codice ufficiale.
Caution: le formule sono quelle del metadato 2026; i nomi delle 19 componenti sono stabili in tutti gli anni 2022–2026, ma per analisi normative su anni precedenti verificare eventuali differenze di formula.

| CLEAN | RAW | Ordine | Codice | Descrizione ufficiale | Formula | Funzione | Anni RAW |
|---|---|---:|---|---|---|---|---|
| `popolazione` | `POPOLAZIONE` | 3 | INT1 | Popolazione residente* | `—` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `fondo_sper_riequilibrio_2018` | `FONDO_SPER_RIEQUILIBRIO_2018` | 5 | A | Fondo sperimentale di riequilibrio 2018 | `A` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `compensazione_ipt` | `COMPENSAZIONE_IPT` | 6 | B | Compensazione minori introiti IPT | `B` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `contributo_comma_754` | `CONTRIBUTO_COMMA_754` | 7 | C | Contributo comma 754 L. 208/2015 (a riduzione del concorso di cui al comma 418) - dato 2021 | `C` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `contributo_comma_439` | `CONTRIBUTO_COMMA_439` | 8 | D | Contributo comma 439 L. 232/2016 - art. 4 lettera f) DPCM 10/3/2017 (a riduzione del concorso di cui al comma 418) - a regime | `D` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `contributo_comma_838` | `CONTRIBUTO_COMMA_838` | 9 | E | Contributo comma 838 L. 205/2017 (a riduzione del concorso di cui al comma 418) - dato 2021 | `E` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `contributo_fondamentali_prov` | `CONTRIBUTO_FONDAMENTALI_PROV` | 10 | F | Contributo funzioni fondamentali province RSO art. 20 D.L. 50/2017 | `F` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `totale_contributi_fondi_correnti` | `TOTALE_CONTR_FONDI_CORR_2021` | 11 | G | Fondi e contributi di parte corrente 2021 | `G = A+B+C+D+E+F` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `riduzione_69milioni` | `RIDUZIONE_69MILIONI` | 13 | H | Riduzione 69 milioni art. 19 D.L. 66/2014 - Anno 2017 | `H` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_comma_418` | `CONCORSO_COMMA_418` | 14 | I | Concorso alla finanza pubblica comma 418 L. 190/2014 | `I` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_finpubbl_2021` | `CONCORSO_FINPUBBL_2021` | 15 | J | Concorso alla finanza pubblica 2021 | `J = H+I` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_netto_finpubbl_2021` | `CONCORSO_NETTO_FINPUBBL_2021` | 17 | K | Concorso netto alla finanza pubblica 2021 | `K = G+J` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `fabbisogni_standard` | `FABBISOGNI_STANDARD` | 18 | L | Fabbisogni standard | `L` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `capacita_fiscale` | `CAPACITA_FISCALI` | 19 | M | Capacità fiscali | `M` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_netto_finpubbl_standard` | `CONCORSO_NETTO_FINPUBBL_STANDARD` | 20 | N | Concorso netto alla finanza pubblica ripartito con criterio fabbisogni-capacità fiscali | `N` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_netto_finpubbl_storico` | `CONCORSO_NETTO_FINPUBBL_STORICO` | 21 | O | Concorso netto alla finanza pubblica ripartito con criterio storico | `O` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_netto_finpubbl_riassegn` | `CONCORSO_NETTO_FINPUBBL_RIASSEGN` | 22 | P | Concorso netto alla finanza pubblica riassegnato | `P = N+O` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `risorse_aggiuntive` | `RISORSE_AGGIUNTIVE` | 23 | Q | Risorse aggiuntive | `Q` | FPRCM | 2022, 2023, 2024, 2025, 2026 |
| `concorso_netto_finpubbl_resid` | `CONCORSO_NETTO_FINPUBBL_RESID` | 24 | R | Concorso netto alla finanza pubblica residuale | `R = P+Q` | FPRCM | 2022, 2023, 2024, 2025, 2026 |

## Righe di gruppo del file ufficiale

| RAW | Ordine | Codice | Descrizione |
|---|---:|---|---|
| `CONTR_FONDI_CORR` | 4 | GRP1 | CONTRIBUTI E FONDI DI PARTE CORRENTE |
| `CONC_FIN_PUBBL` | 12 | GRP2 | CONCORSO ALLA FINANZA PUBBLICA |
| `RIP_FPRCM` | 16 | GRP3 | RIPARTO FONDI E CONCORSO ALLA FINANZA PUBBLICA |

