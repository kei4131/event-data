import duckdb as d,sys
for src in ['wh','estrada','pred']:
 where="where not (t>=epoch('2026-03-30'::date) and t<epoch('2026-04-11'::date))" if src=='wh' else ''
 print(src,'slots missing stamp_delay_p50 age_known age_p50 age_p99 stale negative valid_single')
 print(d.sql(f"""select count(*),countif(missing),median((t+k+1)*1000-stamp),count(age_ms),median(age_ms),quantile_disc(age_ms,.99),countif(stale),countif(clock_reverse),countif(a>b and b>0 and a<1000 and z>0) from '{sys.argv[1]}/{src}.parquet' {where}""").fetchall()[0])
