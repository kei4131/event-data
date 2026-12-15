# Match archived endpoint prints, and compare the independently captured book.
import duckdb as d,sys
from pathlib import Path
r=Path(sys.argv[1]); d.sql("set threads=3;set memory_limit='5GB'")
d.sql(f"""copy (with prints as (select t,u,stamp//1000-t k,count(*) prints,min(p) minp,max(p) maxp,
list(distinct p order by p) filter(side='BUY') buys from '{r}/tape.parquet' group by all),
other as (select t,sec-t k,tok=up u,v.a wa,v.b wb,-v.neg wz,stamp ws
from '{r}/days/2026-0[34]*.parquet' x join read_csv('{r}/gamma.csv',all_varchar=true) g using(id,cid)
where tok in (up,down) and sec>=t::bigint and sec<t::bigint+300)
select e.*,prints,minp,maxp,coalesce(list_contains(buys,a),false) matched,wa,wb,wz,ws
from '{r}/endpoints.parquet' e left join prints using(t,k,u) left join other using(t,k,u) order by t,k,u)
to '{r}/cross.parquet' (format parquet,compression zstd)""".replace('select t,sec-t k','select t::bigint t,sec-t::bigint k'))
