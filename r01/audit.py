import duckdb as d,sys
from pathlib import Path
old,r=map(Path,sys.argv[1:])
d.sql("set threads=3;set memory_limit='5GB';set preserve_insertion_order=false")
def q(stmt):print(d.sql(stmt).fetchall(),flush=True)
d.sql(f"""create table g as select * from read_csv('{old}/labels.csv',all_varchar=true) where t<'1775853900';
create table s as select s.*,id market_id,if(u,up,down) tok,(s.t+k)*1000+ms stamp from '{old}/seconds.parquet' s join g on s.t=g.t::bigint""")
q("select count(*),sum(n),countif(z=0),countif(z=999999), countif(a<=b),countif(b=10 and a=990),countif(a-b>=100) from s")
q("""select count(*),median(abs(l.ms-r.ms)),countif(l.ms=r.ms),countif(l.a+r.a<1000 or l.b+r.b>1000),countif(l.z>0 and r.z>0),countif(l.a+r.a<1000 or l.b+r.b>1000) filter(l.ms=r.ms) from s l join s r using(t,k) where l.u and not r.u""")
q(f"""select count(*),max(best_ask_size),countif(best_ask_size=0),countif(best_ask_size>=9999.99),countif(best_ask_size=9999.99),countif(best_ask_size<0) from '{old}/orderbook.parquet'""")
q(f"""select count(*),countif(start_ms<prev) from (select stats_min_value::bigint start_ms,lag(stats_max_value::bigint) over(order by row_group_id) prev from parquet_metadata('{old}/orderbook.parquet') where path_in_schema='ts_ms')""")
d.sql(f"""copy (select s.t,k,u,stamp,a,b,z,n,count(*) copies,min(best_ask) low,max(best_ask) high,
min(best_ask_size) minz,max(best_ask_size) maxz,
min(best_ask_size) filter(round(best_ask*1000)=a and round(best_bid*1000)=b) rawz
from '{old}/orderbook.parquet' o join s on s.stamp=o.ts_ms and s.market_id=o.market_id and s.u=(o.outcome='Up')
group by all order by t,k,u) to '{r}/endpoints.parquet' (format parquet)""")
q(f"""select count(*),sum(copies-1),countif(copies>1),countif(low<>high),countif(minz<>maxz),countif(rawz is null),median(rawz) filter(z>0 and a>b and b>0 and a<1000),max(rawz) from '{r}/endpoints.parquet'""")
d.sql(f"""copy (select t::bigint t,outcome='Up' u,timestamp_ms stamp,side,round(price*1000)::int p,size_usdc
from '{old}/ticks.parquet' o join g on g.id=o.market_id and token_id=if(outcome='Up',up,down)
where source='websocket' and timestamp_ms//1000>=t::bigint and timestamp_ms//1000<t::bigint+300 order by t,u,stamp,p,side) to '{r}/tape.parquet' (format parquet,compression zstd)""")
