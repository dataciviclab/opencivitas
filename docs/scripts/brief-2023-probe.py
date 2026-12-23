#!/usr/bin/env python3
"""Probe read-only OpenCivitas per il brief 2023.

Eseguire dalla root del repository opencivitas; l'output viene scritto in
out/brief-2023/oc_brief_outputs.json.
"""
import collections
import csv
import json
import os
from decimal import Decimal
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)

con = duckdb.connect()
def q(sql):
    return con.execute(sql).fetchdf()

out = {}

# 0) Perche' i conteggi 2023 differiscono
out["counts_2023"] = q("""
with f as (select username, join_enti_ok from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')),
i as (select username from read_parquet('out/data/mart/opencivitas_indicatori/2023/mart_comuni.parquet')),
d as (select username from read_parquet('out/data/mart/opencivitas_determinanti/2023/mart_determinanti.parquet'))
select 'fsc_mart' k, count(*) n from f
union all select 'fsc_geo_ok', count(*) from f where join_enti_ok
union all select 'fsc_no_geo', count(*) from f where not join_enti_ok
union all select 'indicatori_mart', count(*) from i
union all select 'determinanti_mart', count(*) from d
union all select 'fsc_x_indicatori', count(*) from f join i using(username)
union all select 'fsc_x_determinanti', count(*) from f join d using(username)
union all select 'triple', count(*) from f join i using(username) join d using(username)
union all select 'fsc_not_indicatori', count(*) from f anti join i using(username)
union all select 'indicatori_not_fsc', count(*) from i anti join f using(username)
union all select 'fsc_not_determinanti', count(*) from f anti join d using(username)
union all select 'determinanti_not_fsc', count(*) from d anti join f using(username)
""")

out["fsc_no_geo_detail"] = q("""
select username, comune, regione, join_enti_ok
from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')
where not join_enti_ok order by username
""")

out["ind_not_fsc"] = q("""
with f as (select username from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet'))
select i.username, i.comune, i.regione, i.popolazione
from read_parquet('out/data/mart/opencivitas_indicatori/2023/mart_comuni.parquet') i
anti join f using(username) order by username
""")

out["det_not_fsc_breakdown"] = q("""
with f as (select username from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')),
d as (select * from read_parquet('out/data/mart/opencivitas_determinanti/2023/mart_determinanti.parquet'))
select case when not regexp_matches(d.username,'^[A-Z]{2}[0-9]{3}SIF') then 'unprefixed' else 'prefixed' end formato,
       d.join_enti_ok, count(*) n
from d anti join f using(username) group by 1,2 order by 1,2
""")

out["fsc_not_det_recoverable"] = q("""
with f as (select username, comune, regione from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok),
d as (select username, comune, regione from read_parquet('out/data/mart/opencivitas_determinanti/2023/mart_determinanti.parquet'))
select count(*) f_not_d, count(*) filter (where d.comune is not null) recoverable_by_name
from f anti join d using(username) left join d on d.comune=f.comune and d.regione=f.regione
""")

# 1) Indicatori: definizioni, copertura, statistiche per anno (solo comuni, IND)
out["definizioni"] = q("""
select anno, ambito, codice_indicatore, descrizione, tipo, funzione
from read_parquet('out/data/mart/opencivitas_glossario/*/mart_metadati.parquet', union_by_name=true)
where codice_indicatore like 'RACC_DIFFER_PERC%'
   or codice_indicatore = 'M_SPAZI_TOT_P'
   or codice_indicatore = 'PERC_COPERTURA_SOC'
order by codice_indicatore, anno
""")

out["indicatori_serie"] = q("""
select anno,
 count(*) filter (where indicatore like 'RACC_DIFFER_PERC%') n_racc,
 count(*) filter (where indicatore like 'RACC_DIFFER_PERC%' and valore_num=0) zero_racc,
 round(median(valore_num) filter (where indicatore like 'RACC_DIFFER_PERC%'),1) racc_med,
 round(avg(valore_num) filter (where indicatore like 'RACC_DIFFER_PERC%'),1) racc_mean,
 round(max(valore_num) filter (where indicatore like 'RACC_DIFFER_PERC%'),1) racc_max,
 count(*) filter (where indicatore like 'M_SPAZI_TOT_P%') n_spazi,
 count(*) filter (where indicatore like 'M_SPAZI_TOT_P%' and valore_num=0) zero_spazi,
 round(median(valore_num) filter (where indicatore like 'M_SPAZI_TOT_P%'),1) spazi_med,
 round(avg(valore_num) filter (where indicatore like 'M_SPAZI_TOT_P%'),1) spazi_mean,
 round(max(valore_num) filter (where indicatore like 'M_SPAZI_TOT_P%'),1) spazi_max,
 count(*) filter (where indicatore like 'PERC_COPERTURA_SOC%') n_soc,
 round(100.0*count(*) filter (where indicatore like 'PERC_COPERTURA_SOC%')/count(distinct username),1) soc_cov_pct,
 round(median(valore_num) filter (where indicatore like 'PERC_COPERTURA_SOC%'),1) soc_med,
 round(avg(valore_num) filter (where indicatore like 'PERC_COPERTURA_SOC%'),1) soc_mean,
 round(max(valore_num) filter (where indicatore like 'PERC_COPERTURA_SOC%'),1) soc_max
from read_parquet('out/data/clean/opencivitas_indicatori/*/*.parquet', union_by_name=true)
where livello_territoriale='comune' and tipo_indicatore='IND'
  and (indicatore like 'RACC_DIFFER_PERC%' or indicatore like 'M_SPAZI_TOT_P%' or indicatore like 'PERC_COPERTURA_SOC%')
group by 1 order by 1
""")

# 2) Finanza 2023: aggregato (somma/somma), media e mediana comunale
out["finanza_regionale_2023"] = q("""
with f as (select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok)
select regione, count(*) n_comuni, round(sum(popolazione)) popolazione,
 round(sum(dotazione_finale_fsc)/sum(popolazione),1) fsc_agg_eur_pc,
 round(avg(dotazione_finale_fsc_procapite),1) fsc_mean_eur_pc,
 round(median(dotazione_finale_fsc_procapite),1) fsc_med_eur_pc,
 round(sum(capacita_fiscale)/sum(popolazione),1) cf_agg_eur_pc,
 round(avg(capacita_fiscale_procapite),1) cf_mean_eur_pc,
 round(median(capacita_fiscale_procapite),1) cf_med_eur_pc,
 round(100*count(*) filter (where fondo_perequativo<0)/count(*),1) pct_contrib_netti
from f group by 1 order by fsc_agg_eur_pc desc
""")

out["finanza_fascia_2023"] = q("""
with f as (select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok)
select case when popolazione<1000 then '01_<1k' when popolazione<5000 then '02_1-5k' when popolazione<15000 then '03_5-15k' when popolazione<50000 then '04_15-50k' else '05_50k+' end fascia,
 count(*) n_comuni, round(sum(popolazione)) popolazione,
 round(sum(dotazione_finale_fsc)/sum(popolazione),1) fsc_agg,
 round(avg(dotazione_finale_fsc_procapite),1) fsc_mean,
 round(median(dotazione_finale_fsc_procapite),1) fsc_med,
 round(sum(capacita_fiscale)/sum(popolazione),1) cf_agg,
 round(avg(capacita_fiscale_procapite),1) cf_mean,
 round(median(capacita_fiscale_procapite),1) cf_med,
 round(100*count(*) filter (where fondo_perequativo<0)/count(*),1) pct_contrib
from f group by 1 order by 1
""")

# 3) Serie 2017-2026 (comuni del mart; 2026 separato)
out["serie_fsc"] = q("""
select anno, count(*) n_comuni, round(sum(popolazione)) popolazione,
 round(sum(dotazione_finale_fsc)/1e9,2) fsc_mld,
 round(sum(dotazione_finale_fsc)/sum(popolazione),1) fsc_agg_pc,
 round(avg(dotazione_finale_fsc_procapite),1) fsc_mean_pc,
 round(median(dotazione_finale_fsc_procapite),1) fsc_med_pc,
 round(sum(capacita_fiscale)/1e9,2) cf_mld,
 round(sum(capacita_fiscale)/sum(popolazione),1) cf_agg_pc,
 round(avg(capacita_fiscale_procapite),1) cf_mean_pc,
 round(median(capacita_fiscale_procapite),1) cf_med_pc,
 round(100*count(*) filter (where fondo_perequativo<0)/count(*),1) pct_contrib
from read_parquet('out/data/mart/opencivitas_fsc_rso/*/mart_compose_comuni.parquet', union_by_name=true)
group by 1 order by 1
""")

out["roma_2025_2026"] = q("""
select anno, count(*) n_comuni, count(*) filter (where username='RM091SIF11US') roma_n,
 round(sum(popolazione)) popolazione
from read_parquet('out/data/mart/opencivitas_fsc_rso/*/mart_compose_comuni.parquet', union_by_name=true)
where anno in (2025,2026) group by 1 order by 1
""")

# 3b) Verifica del rapporto fondo_perequativo / dotazione_finale_fsc (da NON pubblicare come quota)
out["verifica_ratio_perequativo_2023"] = q("""
with f as (
  select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')
  where join_enti_ok and dotazione_finale_fsc is not null and dotazione_finale_fsc <> 0
), r as (
  select *, fondo_perequativo / dotazione_finale_fsc as ratio
  from f
)
select count(*) n,
 count(*) filter (where dotazione_finale_fsc < 0) n_den_neg,
 count(*) filter (where ratio > 1) n_ratio_gt1,
 count(*) filter (where ratio < 0) n_ratio_neg,
 round(min(ratio),2) min_ratio,
 round(median(ratio),2) med_ratio,
 round(quantile_cont(ratio,0.95),2) p95_ratio,
 round(max(ratio),2) max_ratio
from r
""")
out["verifica_ratio_perequativo_esempi_2023"] = q("""
with f as (
  select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')
  where join_enti_ok and dotazione_finale_fsc is not null and dotazione_finale_fsc <> 0
)
select 'den_neg_e_ratio_gt1' caso, count(*) n
from f where dotazione_finale_fsc < 0 and fondo_perequativo / dotazione_finale_fsc > 1
union all
select 'ratio_gt1_totale', count(*) from f where fondo_perequativo / dotazione_finale_fsc > 1
""")

# 3c) Verifica raw (solo comuni, esclusi aggregati ZZ999) per 2020-2021 e 2024-2025
def _raw_num(value):
    s = (value or "").strip()
    if not s:
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        return Decimal(s)
    except Exception:
        return None

def _raw_comuni(year):
    rows = collections.defaultdict(dict)
    path = f"out/data/raw/opencivitas_fsc_rso/{year}/fsc_{year}.csv"
    with open(path, encoding="utf-8-sig") as fh:
        reader = csv.reader(fh, delimiter=";")
        next(reader)
        for row in reader:
            if len(row) < 3:
                continue
            username, component, value = row[0].strip(), row[1].strip(), row[2]
            if username.startswith("ZZ999"):
                continue
            num = _raw_num(value)
            if num is not None:
                rows[username][component] = num
    return rows

_raw = {year: _raw_comuni(year) for year in [2020, 2021, 2024, 2025]}
def _sum_mld(data, component):
    return sum(d.get(component, Decimal(0)) for d in data.values()) / Decimal(1e9)

cf_2020 = _sum_mld(_raw[2020], "CAPACITA_FISCALE")
cf_2021 = _sum_mld(_raw[2021], "CAPACITA_FISCALE")
fabb_2020 = _sum_mld(_raw[2020], "FABBISOGNO_STANDARD")
fabb_2021 = _sum_mld(_raw[2021], "FABBISOGNO_STANDARD")
common_2020_2021 = set(_raw[2020]) & set(_raw[2021])
cf_declined = sum(
    1
    for username in common_2020_2021
    if "CAPACITA_FISCALE" in _raw[2020][username]
    and "CAPACITA_FISCALE" in _raw[2021][username]
    and _raw[2021][username]["CAPACITA_FISCALE"] < _raw[2020][username]["CAPACITA_FISCALE"]
)
out["verifica_raw_2020_2021"] = {
    "n_comuni_2020": len(_raw[2020]),
    "n_comuni_2021": len(_raw[2021]),
    "capacita_fiscale_2020_mld": round(float(cf_2020), 4),
    "capacita_fiscale_2021_mld": round(float(cf_2021), 4),
    "capacita_fiscale_delta_mld": round(float(cf_2021 - cf_2020), 4),
    "fabbisogno_standard_2020_mld": round(float(fabb_2020), 4),
    "fabbisogno_standard_2021_mld": round(float(fabb_2021), 4),
    "fabbisogno_standard_delta_mld": round(float(fabb_2021 - fabb_2020), 4),
    "gap_fabbisogno_capacita_2020_mld": round(float(fabb_2020 - cf_2020), 4),
    "gap_fabbisogno_capacita_2021_mld": round(float(fabb_2021 - cf_2021), 4),
    "comuni_con_capacita_in_calo_2020_2021": cf_declined,
    "comuni_confrontabili": len(common_2020_2021),
}
out["verifica_raw_2024_2025"] = {
    "n_comuni_2024": len(_raw[2024]),
    "n_comuni_2025": len(_raw[2025]),
    "componenti_mld": {
        k: {
            "2024": round(float(_sum_mld(_raw[2024], k)), 4),
            "2025": round(float(_sum_mld(_raw[2025], k)), 4),
            "delta": round(float(_sum_mld(_raw[2025], k) - _sum_mld(_raw[2024], k)), 4),
        }
        for k in [
            "DOTAZIONE_FINALE_FSC", "DOTAZIONE_NETTA_FSC",
            "CAPACITA_FISCALE", "FABBISOGNO_STANDARD", "FONDO_PEREQUATIVO",
            "FONDO_FSC_STANDARD", "FONDO_FSC_STORICO", "RISORSE_AGGIUNTIVE",
            "RISORSE_SERVIZI_SOCIALI", "RISORSE_SERVIZI_SOCIALI_FELS",
            "RISORSE_ASILI_NIDO", "RISORSE_ASILI_NIDO_FELS",
            "RISORSE_TRASPORTO_STUD_DISABILI", "RISORSE_TRASP_STUD_DISABILI_FELS",
        ]
    },
}

# 4) Servizi 2023 sul perimetro FSC join_enti_ok = 6553
base = """
with f as (select username, regione, popolazione from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok),
i as (select username,
 max(case when indicatore like 'RACC_DIFFER_PERC%' then valore_num end) racc,
 max(case when indicatore like 'M_SPAZI_TOT_P%' then valore_num end) spazi,
 max(case when indicatore like 'PERC_COPERTURA_SOC%' then valore_num end) soc
 from read_parquet('out/data/clean/opencivitas_indicatori/2023/opencivitas_indicatori_2023_clean.parquet')
 where livello_territoriale='comune' and tipo_indicatore='IND' group by 1)
"""
out["servizi_regionale_2023"] = q(base + """
select f.regione, count(*) n,
 count(i.racc) n_racc, round(avg(i.racc),1) racc_mean, round(median(i.racc),1) racc_med,
 count(i.spazi) n_spazi, round(avg(i.spazi),1) spazi_mean, round(median(i.spazi),1) spazi_med,
 count(i.soc) n_soc, round(100.0*count(i.soc)/count(*),1) soc_cov_pct, round(avg(i.soc),1) soc_mean, round(median(i.soc),1) soc_med
from f left join i using(username) group by 1 order by racc_med desc
""")

out["servizi_fascia_2023"] = q(base + """
select case when f.popolazione<1000 then '01_<1k' when f.popolazione<5000 then '02_1-5k' when f.popolazione<15000 then '03_5-15k' when f.popolazione<50000 then '04_15-50k' else '05_50k+' end fascia,
 count(*) n, round(median(i.racc),1) racc_med, round(median(i.spazi),1) spazi_med,
 round(median(i.soc),1) soc_med, count(i.soc) n_soc, round(100.0*count(i.soc)/count(*),1) soc_cov_pct
from f join i using(username) group by 1 order by 1
""")

# 5) Livello B: correlazioni descrittive 2023 (Pearson e Spearman)
out["correlazioni_2023"] = q(base + """,
j as (select f.*, i.racc, i.spazi, i.soc from f join i using(username)),
r as (select *, rank() over(order by popolazione) r_pop,
 rank() over(order by racc) r_racc, rank() over(order by spazi) r_spazi, rank() over(order by soc) r_soc from j)
select count(*) n,
 round(corr(popolazione,racc),3) pearson_pop_racc, round(corr(popolazione,spazi),3) pearson_pop_spazi, round(corr(popolazione,soc),3) pearson_pop_soc,
 round(corr(r_pop,r_racc),3) spearman_pop_racc, round(corr(r_pop,r_spazi),3) spearman_pop_spazi, round(corr(r_pop,r_soc),3) spearman_pop_soc
from r
""")

# correlazioni finanza-servizi richiedono i campi finanza: uso join diretto
out["correlazioni_finanza_servizi_2023"] = q("""
with f as (select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok),
i as (select username,
 max(case when indicatore like 'RACC_DIFFER_PERC%' then valore_num end) racc,
 max(case when indicatore like 'M_SPAZI_TOT_P%' then valore_num end) spazi,
 max(case when indicatore like 'PERC_COPERTURA_SOC%' then valore_num end) soc
 from read_parquet('out/data/clean/opencivitas_indicatori/2023/opencivitas_indicatori_2023_clean.parquet')
 where livello_territoriale='comune' and tipo_indicatore='IND' group by 1),
j as (select f.*, i.racc, i.spazi, i.soc from f join i using(username)),
r as (select *, rank() over(order by capacita_fiscale_procapite) r_cf, rank() over(order by dotazione_finale_fsc_procapite) r_fsc,
 rank() over(order by fondo_perequativo_procapite) r_fp, rank() over(order by racc) r_racc,
 rank() over(order by spazi) r_spazi, rank() over(order by soc) r_soc from j)
select count(*) n,
 round(corr(capacita_fiscale_procapite,racc),3) p_cf_racc, round(corr(dotazione_finale_fsc_procapite,racc),3) p_fsc_racc, round(corr(fondo_perequativo_procapite,racc),3) p_fp_racc,
 round(corr(capacita_fiscale_procapite,spazi),3) p_cf_spazi, round(corr(dotazione_finale_fsc_procapite,spazi),3) p_fsc_spazi, round(corr(fondo_perequativo_procapite,spazi),3) p_fp_spazi,
 round(corr(capacita_fiscale_procapite,soc),3) p_cf_soc, round(corr(dotazione_finale_fsc_procapite,soc),3) p_fsc_soc, round(corr(fondo_perequativo_procapite,soc),3) p_fp_soc,
 round(corr(r_cf,r_racc),3) s_cf_racc, round(corr(r_fsc,r_racc),3) s_fsc_racc, round(corr(r_fp,r_racc),3) s_fp_racc,
 round(corr(r_cf,r_spazi),3) s_cf_spazi, round(corr(r_fsc,r_spazi),3) s_fsc_spazi, round(corr(r_fp,r_spazi),3) s_fp_spazi,
 round(corr(r_cf,r_soc),3) s_cf_soc, round(corr(r_fsc,r_soc),3) s_fsc_soc, round(corr(r_fp,r_soc),3) s_fp_soc
from r
""")

out["contribuenti_vs_beneficiari_2023"] = q("""
with f as (select * from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet') where join_enti_ok),
i as (select username,
 max(case when indicatore like 'RACC_DIFFER_PERC%' then valore_num end) racc,
 max(case when indicatore like 'M_SPAZI_TOT_P%' then valore_num end) spazi,
 max(case when indicatore like 'PERC_COPERTURA_SOC%' then valore_num end) soc
 from read_parquet('out/data/clean/opencivitas_indicatori/2023/opencivitas_indicatori_2023_clean.parquet')
 where livello_territoriale='comune' and tipo_indicatore='IND' group by 1)
select case when f.fondo_perequativo<0 then 'contribuente_netto' else 'beneficiario' end gruppo,
 count(*) n, round(median(i.racc),1) racc_med, round(median(i.spazi),1) spazi_med, round(median(i.soc),1) soc_med
from f join i using(username) group by 1 order by 1
""")

# 6) Eccezioni / qualita' da citare
out["eccezioni"] = {
    "liguria_2023_medie": q("""
      select count(*) n, round(avg(dotazione_finale_fsc_procapite),1) mean_pc,
             round(median(dotazione_finale_fsc_procapite),1) med_pc,
             round(sum(dotazione_finale_fsc)/sum(popolazione),1) agg_pc,
             min(dotazione_finale_fsc_procapite) min_pc, max(dotazione_finale_fsc_procapite) max_pc,
             count(*) filter (where abs(dotazione_finale_fsc_procapite)>1000) extreme
      from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')
      where regione='LIGURIA' and join_enti_ok
    """).to_dict("records"),
    "liguria_estremi": q("""
      select username, comune, popolazione, dotazione_finale_fsc_procapite
      from read_parquet('out/data/mart/opencivitas_fsc_rso/2023/mart_compose_comuni.parquet')
      where regione='LIGURIA' and join_enti_ok
      order by dotazione_finale_fsc_procapite limit 5
    """).to_dict("records"),
    "spazi_outlier": q("""
      select anno, username, valore_num from read_parquet('out/data/clean/opencivitas_indicatori/*/*.parquet', union_by_name=true)
      where livello_territoriale='comune' and tipo_indicatore='IND' and indicatore='M_SPAZI_TOT_P' and valore_num>100 order by anno
    """).to_dict("records"),
    "soc_gt100": q("""
      select anno, count(*) n, round(max(valore_num),1) max_val from read_parquet('out/data/clean/opencivitas_indicatori/*/*.parquet', union_by_name=true)
      where livello_territoriale='comune' and tipo_indicatore='IND' and indicatore='PERC_COPERTURA_SOC' and valore_num>100 group by 1 order by 1
    """).to_dict("records"),
    "rifiuti_2018_code": q("""
      select indicatore, count(*) n from read_parquet('out/data/clean/opencivitas_indicatori/2018/opencivitas_indicatori_2018_clean.parquet')
      where livello_territoriale='comune' and tipo_indicatore='IND' and indicatore like '%RIFIUTI%' group by 1
    """).to_dict("records"),
}

OUTPUT = ROOT / "out" / "brief-2023" / "oc_brief_outputs.json"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT, "w") as fh:
    json.dump({k: (v.to_dict("records") if hasattr(v, "to_dict") else v) for k, v in out.items()}, fh, ensure_ascii=False, indent=2, default=str)

for k, v in out.items():
    print("\n===", k)
    if hasattr(v, "to_string"):
        print(v.to_string(index=False))
    else:
        print(json.dumps(v, ensure_ascii=False, indent=2, default=str))
