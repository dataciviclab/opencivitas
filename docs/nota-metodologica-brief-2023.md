# Nota metodologica — Brief 2023

Documento di supporto al [brief 2023](brief-2023.md). Descrive perimetro, fonti, definizioni, controlli e limiti.

**Legenda:** **[V]** verificato sui dati o su fonti ufficiali in questa fase di lavoro · **[D]** da approfondire.

---

## 1. Perimetro e fonti

- **Fonte dati:** OpenCivitas / Sogei — FSC 2017–2026, indicatori di servizio 2017–2023, glossario indicatori, anagrafica enti FSC 2025.
- **Fonti ufficiali di contesto:** Nota illustrativa della determinazione del FSC 2025 e 2026; Metadati variabili FSC 2023; “Le Metodologie dei FaS: annualità confrontabili” (01/10/2026); pagine OpenCivitas “Per saperne di più”, “Fabbisogni Standard”, “Glossario”.
- **Unità di analisi:** comuni delle 15 Regioni a Statuto Ordinario (RSO). Esclusi aggregati regionali, ITALIA, aree (`livello_territoriale != 'comune'`) e gli enti di area vasta (FPRCM).
- **Anno base 2023:** ultimo anno con FSC, determinanti e indicatori disponibili insieme. Sovrapposizione finanza × servizi: **2017, 2018, 2021, 2022, 2023** [V]. 2019: FSC assente; 2020: determinanti e indicatori assenti.
- **Popolazione:** popolazione FSC, usata come denominatore unico. Non viene mescolata con la popolazione derivata dei determinanti.
- **Perimetro servizi 2023:** 6.553 comuni FSC con geografia (`join_enti_ok=true`). Indicatori filtrati da clean con `livello_territoriale='comune'` e `tipo_indicatore='IND'`.
- **Perché non usiamo gli aggregati precomputati degli indicatori:** le statistiche del brief sono calcolate direttamente dal clean sui soli comuni, senza sommari che mescolano comuni, regioni e ITALIA.

## 2. Perché i conteggi 2023 differiscono

| Passaggio | Conteggio | Spiegazione [V] |
|---|---:|---|
| Clean FSC 2023 | 6.578 righe | 6.562 comuni + 15 regioni + 1 ITALIA |
| `mart_compose_comuni` 2023 | 6.562 comuni | solo `livello_territoriale='comune'` |
| di cui con geografia | 6.553 | 9 comuni con `join_enti_ok=false` (geografia NULL) |
| `mart_comuni` indicatori 2023 | 6.557 comuni | 6.553 comuni FSC con geografia + 4 comuni presenti in indicatori/support ma assenti nella partizione FSC 2023: Setteville, Uggiate con Ronago, Santa Caterina d’Este, Sovizzo |
| `mart_determinanti` 2023 | 6.557 comuni | stessa dimensione del mart indicatori |
| FSC × indicatori | 6.553 | tutti i 6.553 comuni FSC con geografia; i 9 FSC senza geografia non hanno riga indicatori |
| FSC × determinanti | 6.542 | 11 comuni FSC con geografia non sono nel mart determinanti (non recuperabili per nome); dopo la normalizzazione dello `username` canonico i 91 casi con username troncato (`NA001SIF11MT` vs `001SIF11MT`) sono agganciati |
| Triplo join | 6.542 | coincide con FSC × determinanti: i 6.542 hanno tutti anche indicatori |

Query di riproduzione: `scripts/brief-2023-probe.py` (sezione `counts_2023`).

## 3. Indicatori di servizio scelti e metriche

| Codice | Definizione glossario | Unità | Anni | Copertura comuni | Segnali di qualità [V] |
|---|---|---|---|---:|---|
| `RACC_DIFFER_PERC` (`_2017`, `_2018` per 2017/2018) | Raccolta differenziata - % | % | 2017–2023 (no 2020) | 6.627→6.557; 100% del perimetro con dato | max ≤100%; zeri 14–35 comuni/anno (0,2–0,5%) |
| `M_SPAZI_TOT_P` | Mq plessi comunali e statali - Mq per abitante tra 3 e 14 anni | mq per residente 3–14 anni | 2017–2023 (no 2020) | 6.624→6.553 (~99,9%; 6.549/6.553 nel 2023) | zeri 570–633/anno (8,7–9,7%); 1 outlier >100/anno (max 152 nel 2022) |
| `PERC_COPERTURA_SOC` | Utenti totali rispetto alla popolazione residente - Servizi Sociali al netto del servizio di Asilo Nido - % | % residenti | 2017–2023 (no 2020) | 5.649→5.712; 79,4–87,1%; 5.708/6.553 nel 2023 | 2017–2019: 5–9 comuni/anno >100% (max 130,5); 2021–2023 nessuno >100% (max 70,8) |

**Esclusi:** `M_REFEZIONE_PERC` e `M_TRASPORTO_UTENTI_PERC` (valori >100% fino a 243,6% e 300% [V]); `COPERTURA_NID_NEW` (44–54% zeri; max 78.080% nel 2022 [V]); `RIFIUTI_URBANI_P_KG` (codice diverso nel 2018, massimi >3.000 kg/ab [V]). `nido_mq_per_utente` in `mart_comuni` deriva da `SUPERF_TOT_C` (“Superficie degli spazi adibiti ad Asilo Nido - mq per utente”), non da `COPERTURA_NID_NEW` [V].

**Metriche:**
- **Rapporto tra totali** = somma del totale / somma della popolazione; misura il valore medio ponderato per popolazione.
- **Media comunale** = media aritmetica dei valori pro capite dei comuni; sensibile alle code estreme.
- **Mediana comunale** = valore centrale della distribuzione dei comuni; robusta alle code.
- Per i servizi: mediane (e medie dove indicato) sui comuni con dato; niente media ponderata perché il clean non espone numeratori/denominatori separati.

**Caso Liguria 2023 [V]:** rapporto tra totali 63,4 €/ab, media comunale 20,6 €/ab, mediana 93,5 €/ab; 2 comuni con |pro capite| > 1.000 €/ab (Portofino −2.532,6 €/ab; Bonassola −1.064,7 €/ab).

## 4. Definizioni FSC e verifiche

### 4.1 Perché non pubblichiamo `fondo_perequativo / dotazione_finale_fsc`

Non è una percentuale di FSC finanziata dalla perequazione e non va usato come tale.

- 2023, comuni con geografia (6.553): `FONDO_PEREQUATIVO` somma **1,090 mld €**; `DOTAZIONE_FINALE_FSC` somma **6,294 mld €** (17,3%): non è il 45,5% della funzione perequativa citato dal glossario OpenCivitas per il 2023 [V].
- Distribuzione del rapporto pro comune 2023 (n=6.553): **379** hanno denominatore negativo; **375 di questi** hanno rapporto >1; **697** in totale hanno rapporto >1; **1.577** hanno rapporto negativo; min −196,08, mediana 0,42, p95 1,81, max 290,69 [V].
- Metadati ufficiali FSC 2023 (OpenCivitas, `2023_Metadati_FSC_1_2023.xlsx`): `FONDO_PEREQUATIVO F = D - E` (Fabbisogno standard − Capacità fiscale); `FONDO_FSC_STORICO H = C*(1-G)`; `FONDO_FSC_STANDARD I = F*G`; `DOTAZIONE_NETTA_FSC T = H+I+J+K+L+M+N+O+P+Q+R+S`; `DOTAZIONE_FINALE_FSC V = T + U` dove `U = QUOTA_DI_ALIMENTAZIONE` [V].
- **Decisione:** il brief non cita il rapporto; usa separatamente `fondo_perequativo` (negativo = contribuente netto), `dotazione_finale_fsc` e la quota di comuni con fondo perequativo negativo.

### 4.2 Calo capacità fiscale 2020→2021

- Somma comuni: capacità fiscale **25,527 mld € (2020) → 18,961 mld € (2021)**, −6,566 mld (−25,7%); fabbisogno standard **26,618 → 20,053 mld €**, stessa variazione −6,566 mld; **6.565 comuni su 6.565** con capacità in calo [V].
- Il divario fabbisogno − capacità resta **1,091 mld €** in entrambi gli anni [V].
- Fonte ufficiale: dal riparto FSC 2021 è applicata la neutralizzazione completa della componente rifiuti, esclusa contemporaneamente da fabbisogni standard e capacità fiscale complessiva (art. 37 DL 50/2017; L. 232/2016 art. 1 c. 449 lett. c; CTFS 13 ottobre 2020; Note FSC 2021/2023/2025) [V].
- **Decisione:** flag obbligatorio; la serie capacità fiscale/fabbisogni non è confrontabile prima/dopo 2021. Il calo non è un fenomeno economico.

### 4.3 Variazione FSC 2024→2025

- Dati raw comuni: `DOTAZIONE_FINALE_FSC` **6,573 mld (2024) → 6,035 mld (2025)**, −0,537 mld (−8,2%); `DOTAZIONE_NETTA_FSC`: 4,040 → 3,502 mld.
- `CAPACITA_FISCALE`: 19,119 → 19,703 mld (+0,584); `FABBISOGNO_STANDARD`: 20,210 → 20,794 mld (+0,584); divario resta 1,091 mld.
- `FONDO_PEREQUATIVO`: 1,091 mld in entrambi gli anni.
- Riorganizzazione voci di servizio: `RISORSE_SERVIZI_SOCIALI` 0,346 + `RISORSE_ASILI_NIDO` 0,180 + `RISORSE_TRASPORTO_STUD_DISABILI` 0,068 = 0,594 mld (2024) → `..._FELS` 0,391 + 0,237 + 0,084 = 0,712 mld (2025), +0,118.
- `FONDO_FSC_STANDARD` +0,082; `FONDO_FSC_STORICO` −0,082; `RISORSE_AGGIUNTIVE` +0,056.
- **Chiusura del divario di 56 mln [V]:** la Nota illustrativa FSC 2025 (09/06/2025) dà dotazione finale RSO **5.979.296.592 €** e riparto dei 560 mln per le RSO **499.752.329 €**. Il raw OpenCivitas 2025 dà `DOTAZIONE_FINALE_FSC` **6.035.296.592 €** e `RISORSE_AGGIUNTIVE` **555.752.329 €** (2024: 499.752.329 €, +56.000.000 € esatti). Sottraendo i 56 mln, il raw coincide all’euro con la nota ufficiale. I 56 mln corrispondono al fondo di correzione del riparto 2025 previsto dalla L. 207/2024, art. 1, comma 754, registrato da OpenCivitas dentro `RISORSE_AGGIUNTIVE` [V importo e campo; attribuzione normativa da fonte esterna].
- Fonte ufficiale di contesto: FSC 2025 dotazione finale totale 6.753,6 mln € contro 7.166,5 mln € del 2024; RSO 5.979,3 contro 6.331,5 mln € (−5,6%); dal 2025 le risorse per obiettivi di servizio sono ripartite nel FELS (Nota FSC 2025; DPCM 16 aprile 2025) [V].
- **Decisione:** il brief presenta i 56 mln come fondo di correzione dentro le risorse aggiuntive; al netto, il dato 2025 coincide con la nota ufficiale. Il calo non è una perdita di capacità o fabbisogno (entrambi +0,584 mld).

### 4.4 Roma Capitale e 2026

La Nota illustrativa FSC 2026 conferma che l’art. 1, comma 681, L. 199/2025 esclude Roma Capitale, dal 2026, dalle modalità di riparto basate su capacità fiscale e fabbisogni standard. Il 2026 è tenuto fuori dalla serie storica: 6.556 comuni, Roma assente (`RM091SIF11US`), popolazione 47.444.335 contro 50.224.479 del 2025 [V].

### 4.5 Confrontabilità delle annualità FaS

“Le Metodologie dei FaS: annualità confrontabili” (01/10/2026) ricorda che un’annualità con una nuova metodologia non è confrontabile con le precedenti; la confrontabilità è garantita solo con la stessa metodologia e aggiornamenti della base dati. Le tabelle ufficiali distinguono le annualità per funzione/servizio [V].

## 5. Verifica raw → clean → mart

**Esito per i dati del brief:** i campi e i tre indicatori usati sono riconciliati raw → clean → mart; i numeri del brief sono confermati. La verifica non certifica l’intero patrimonio né tutti gli output del repository.

- **FSC 2017–2026:** righe e utenti raw = clean per ogni anno (es. 2017: 6.581; 2023: 6.578; 2025: 6.573; 2026: 6.572); 0 duplicati, 0 errori di parsing, 0 mismatch sui 6 campi chiave [V].
- **`mart_compose_comuni`:** righe = clean comuni per tutti gli anni; formule pro capite verificate: 0 errori [V].
- **Indicatori del brief 2017–2023:** righe raw selezionate − valori vuoti = righe clean; 0 errori di parsing; tutti `tipo_indicatore='IND'` e `join_metadati_ok=true`; 0 duplicati di chiave. Per il 2023: 18.912 righe raw, 18.912 match, 0 differenze di valore [V].
- **`mart_comuni`:** sui comuni agganciati, `raccolta_differenziata_pct` e `mq_scuole_per_ab` coincidono col clean in tutti gli anni [V].
- **Support enti 2025:** username raw XLSX = clean (6.573 righe); i 6 `regione_istat_cod=0` sono già nel file sorgente, non introdotti dalla pipeline [V].
- **Determinanti:** `F_DENSITA_MEAN` e `F_IMMOBILI_TOTALI_P` sono vuote nel raw 2017–2019 e valorizzate nel raw 2021–2023: la nullità 2017–2019 è della fonte. `det_immobili` non è nullo in tutti gli anni [V].
- **Pipeline end-to-end:** eseguita con successo sul branch `fix/portale-retry` (run `51468407347`), con sync GCS e aggiornamento registry (#29) [V].
- **Non verificato:** riconciliazione riga-per-riga di tutti i 16,7 milioni di righe indicatori e di tutti gli indicatori; determinanti raw→clean oltre ai controlli di nullità; FPRCM; glossario.

## 6. Limiti principali

- 2019 assente nel FSC; 2020 assente in determinanti e indicatori; il metadato 2018 `servizi_totali` è stato recuperato dal portale e integrato nel glossario (PR #25).
- 2021: neutralizzazione rifiuti; 2026: Roma Capitale esclusa dal riparto standard — mostrare separato, non in serie.
- `codice_istat` comunale: esposto in clean/mart dal lookup `comuni_master` (snapshot 2026) come campo nullable con flag `join_comuni_master_ok`; nel perimetro 2023 copre 6.550/6.553 comuni (fuori CASTEGNERO, LIRIO, NANTO) e resta nullo per i comuni non agganciati all'anagrafica. I join esterni/mappe richiedono di gestire i NULL; `username` non stabile tra anni (91 casi Campania).
- `PERC_COPERTURA_SOC`: copertura 68–95% tra regioni e valori >100% nel 2017–2019; `M_SPAZI_TOT_P`: ~9% zeri da trattare come dato dichiarato, non necessariamente assenza; `RACC_DIFFER_PERC`: pochi zeri.
- Il brief è descrittivo: niente giudizi di efficienza, niente causalità, niente classifiche complessive dei servizi. Una correlazione debole non dimostra che le risorse siano irrilevanti.

## 7. Riproduzione e materiali

- Query e verifiche: [`scripts/brief-2023-probe.py`](scripts/brief-2023-probe.py) (eseguire dalla root del repository; output in `out/brief-2023/oc_brief_outputs.json`).
- Grafici: `docs/assets/brief-2023/`.
- Brief: [`brief-2023.md`](brief-2023.md).
