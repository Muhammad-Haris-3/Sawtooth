"""Build the two small CSVs the Power BI dashboard reads. Run from the repo root:
    python powerbi/prepare.py
"""
import duckdb

P = "data/parquet"

# National nurse staffing by day of week, from 14.7M daily payroll rows (2017 Q1 - 2019 Q3).
duckdb.sql(f"""
COPY (
  SELECT isodow(workdate::DATE) AS dow, dayname(workdate::DATE) AS weekday,
         CASE WHEN isodow(workdate::DATE) >= 6 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
         round(sum(hrs_rndon + hrs_rnadmin + hrs_rn + hrs_lpnadmin + hrs_lpn + hrs_cna + hrs_natrn + hrs_medaide)
               / sum(mdscensus), 3) AS nurse_hours_per_resident,
         round(sum(hrs_rndon + hrs_rnadmin + hrs_rn) / sum(mdscensus), 3) AS rn_hours_per_resident,
         round(sum(hrs_cna + hrs_natrn + hrs_medaide) / sum(mdscensus), 3) AS aide_hours_per_resident
  FROM '{P}/pbj_*.parquet' WHERE mdscensus > 0
  GROUP BY ALL ORDER BY dow
) TO 'powerbi/weekday_staffing.csv' (HEADER)""")

# One row per nursing home, current CMS Care Compare snapshot.
duckdb.sql(f"""
COPY (
  SELECT cms_certification_number_ccn AS ccn, provider_name AS name, state,
         CASE WHEN ownership_type ILIKE 'For profit%' THEN 'For profit'
              WHEN ownership_type ILIKE 'Non profit%' THEN 'Non profit'
              ELSE 'Government' END AS ownership,
         number_of_certified_beds AS beds, overall_rating, staffing_rating,
         reported_total_nurse_staffing_hours_per_resident_per_day AS nurse_hprd,
         total_number_of_nurse_staff_hours_per_resident_per_day_on_the_weekend AS nurse_hprd_weekend,
         reported_rn_staffing_hours_per_resident_per_day AS rn_hprd,
         registered_nurse_hours_per_resident_per_day_on_the_weekend AS rn_hprd_weekend,
         total_nursing_staff_turnover AS staff_turnover_pct,
         number_of_fines AS fines, total_amount_of_fines_in_dollars AS fines_usd,
         latitude AS lat, longitude AS lon
  FROM '{P}/nh_provider_info.parquet'
) TO 'powerbi/facilities.csv' (HEADER)""")

print(duckdb.sql("SELECT * FROM 'powerbi/weekday_staffing.csv'").fetchall())
print(duckdb.sql("""
  SELECT count(*), round(avg(nurse_hprd), 2), round(avg(nurse_hprd_weekend), 2),
         round(avg(rn_hprd), 2), round(avg(rn_hprd_weekend), 2), round(sum(fines_usd) / 1e6, 1),
         round(avg(staff_turnover_pct), 1), round(avg(overall_rating), 2)
  FROM 'powerbi/facilities.csv'""").fetchall())
print(duckdb.sql("""
  SELECT ownership, count(*), round(avg(nurse_hprd), 2), round(avg(overall_rating), 2), round(avg(staff_turnover_pct), 1)
  FROM 'powerbi/facilities.csv' GROUP BY 1 ORDER BY 2 DESC""").fetchall())
