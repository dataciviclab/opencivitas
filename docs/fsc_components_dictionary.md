# FSC — Dizionario ufficiale delle componenti esposte nel CLEAN

Fonte: `_local/dossiers/opencivitas/fonti/fsc_meta_2023.xlsx` (identico a `fsc_meta_2024.xlsx`; il 2024 ha accenti corrotti, usiamo il 2023). 
File ufficiale: 29 righe = 25 componenti + 4 righe di gruppo (`DATI_INT`, `RIP_RIS_STO`, `RIP_RIS_STA`, `DOT_FSC`), escluse da questa tabella.

Copertura: **25/32 componenti** hanno descrizione/formula ufficiale nei metadati 2023–2024; le 7 mancanti sono elencate in fondo e restano da documentare da fonti più recenti.
Le colonne `CLEAN` e `RAW` sono il mapping usato da `datasets/opencivitas-fsc-rso/sql/clean.sql`; `ANNI RAW` indica in quali anni la componente compare nel RAW.

| CLEAN | RAW | Ordine | Codice | Descrizione ufficiale | Formula | Funzione | Anni RAW |
|---|---|---:|---|---|---|---|---|
| `popolazione` | `POPOLAZIONE` | 3 | INT1 | Popolazione residente | `—` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `totale_risorse_storiche` | `TOTALE_RISORSE_STORICHE` | 5 | A | Totale delle risorse storiche | `A` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `imu_tasi_standard` | `IMU_TASI_STANDARD` | 6 | B | IMU e TASI standard | `B` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `imu_standard` | `IMU_STANDARD` | 7 | B1 | di cui IMU | `—` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `tasi_standard` | `TASI_STANDARD` | 8 | B2 | di cui TASI | `—` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `fondo_storico` | `FONDO_STORICO` | 9 | C | Fondo a compensazione delle risorse storiche | `C = A-B` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `fabbisogno_standard` | `FABBISOGNO_STANDARD` | 11 | D | Fabbisogno standard | `D` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `capacita_fiscale` | `CAPACITA_FISCALE` | 12 | E | Capacità fiscale | `E` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `fondo_perequativo` | `FONDO_PEREQUATIVO` | 13 | F | Fondo perequativo | `F = D-E` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `percentuale_standard` | `PERCENTUALE_STANDARD` | 15 | G | Percentuale di applicazione del riparto standard | `G` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `fondo_fsc_storico` | `FONDO_FSC_STORICO` | 16 | H | Fondo di solidarietà assegnato con il metodo storico | `H = C*(1-G)` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `fondo_fsc_standard` | `FONDO_FSC_STANDARD` | 17 | I | Fondo di solidarietà assegnato con il metodo fabbisogni-capacità fiscali | `I = F*G` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `correttivo_450` | `CORRETTIVO_450` | 18 | J | Correttivo statistico (art. 1, comma 450, L. 232/2016) | `J` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `correttivo_449dbis` | `CORRETTIVO_449DBIS` | 19 | K | Contributo aggiuntivo (art. 1, comma 449 d-bis, L. 232/2016) | `K` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `totale_riduzioni_rettifiche` | `TOTALE_RIDUZIONI_RETTIFICHE` | 20 | L | Totale delle riduzioni e rettifiche | `L` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `ristoro_imu_tasi` | `RISTORO_IMU_TASI` | 21 | M | Compensazione dei minori introiti IMU e TASI | `M` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `contributo_piccoli_comuni` | `CONTRIBUTO_PICCOLI_COMUNI` | 22 | N | Contributo per i comuni fino a 5.000 abitanti con dotazione FSC negativa (art. 1, comma 449 d-ter, L. 232/2016) | `N` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `risorse_servizi_sociali` | `RISORSE_SERVIZI_SOCIALI` | 23 | O | Risorse per lo sviluppo dei servizi sociali (art. 1, comma 449 d-quinquies, L. 232/2016) | `O` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `risorse_aggiuntive` | `RISORSE_AGGIUNTIVE` | 24 | P | Risorse aggiuntive (art. 1, comma 449 d-quater, L. 232/2016) | `P` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `risorse_asili_nido` | `RISORSE_ASILI_NIDO` | 25 | Q | Risorse per l'incremento del numero dei posti nei servizi educativi per l'infanzia (art. 1, comma 449 d-sexies, L. 232/2016) | `Q` | FSC | 2022, 2023, 2024, 2025, 2026 |
| `risorse_trasporto_stud_disabili` | `RISORSE_TRASPORTO_STUD_DISABILI` | 26 | R | Risorse per il potenziamento del trasporto scolastico di studenti disabili (art. 1, comma 449 d-octies, L. 232/2016) | `R` | FSC | 2022, 2023, 2024, 2025, 2026 |
| `accantonamento_finale` | `ACCANTONAMENTO_FINALE` | 27 | S | Accantonamento finale | `S` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `dotazione_netta_fsc` | `DOTAZIONE_NETTA_FSC` | 28 | T | Dotazione netta del Fondo di Solidarietà Comunale | `T = H+I+J+K+L+M+N+O+P+Q+R+S` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `quota_di_alimentazione` | `QUOTA_DI_ALIMENTAZIONE` | 29 | U | Restituzione della quota di alimentazione FSC | `U` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |
| `dotazione_finale_fsc` | `DOTAZIONE_FINALE_FSC` | 30 | V | Dotazione finale del Fondo di Solidarietà Comunale | `V = T+U` | FSC | 2017, 2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026 |

## Componenti senza metadato ufficiale 2023–2024 (7/32)

| CLEAN | RAW | Anni RAW | Nota |
|---|---|---|---|
| `effetto_perequazione` | `EFFETTO_PEREQUAZIONE` | 2017, 2018, 2020, 2021 | componente presente solo 2017–2021; recuperare il metadato ufficiale dell'anno pertinente |
| `risorse_asili_nido_fels` | `RISORSE_ASILI_NIDO_FELS` | 2025, 2026 | componente FELS 2025–2026; la nota FSC 2025/2026 cita il FELS ma senza formula/descrizione strutturata |
| `risorse_servizi_sociali_fels` | `RISORSE_SERVIZI_SOCIALI_FELS` | 2025, 2026 | componente FELS 2025–2026; la nota FSC 2025/2026 cita il FELS ma senza formula/descrizione strutturata |
| `risorse_storiche_di_riferimento` | `RISORSE_STORICHE_DI_RIFERIMENTO` | 2017, 2018, 2020, 2021 | componente presente solo 2017–2021; recuperare il metadato ufficiale dell'anno pertinente |
| `risorse_trasp_stud_disabili_fels` | `RISORSE_TRASP_STUD_DISABILI_FELS` | 2025, 2026 | componente FELS 2025–2026; la nota FSC 2025/2026 cita il FELS ma senza formula/descrizione strutturata |
| `variazione_annuale_fsc` | `VARIAZIONE_ANNUALE_FSC` | 2017, 2018, 2020, 2021 | componente presente solo 2017–2021; recuperare il metadato ufficiale dell'anno pertinente |
| `variazione_annuale_fsc_perc` | `VARIAZIONE_ANNUALE_FSC_PERC` | 2017, 2018, 2020, 2021 | componente presente solo 2017–2021; recuperare il metadato ufficiale dell'anno pertinente |

