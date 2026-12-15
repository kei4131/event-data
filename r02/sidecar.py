"""Reconstruct event x second x side quality flags without changing the frozen scan."""
import sys
from pathlib import Path
import duckdb as d
r,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
d.sql("set threads=2;set timezone='UTC';set memory_limit='2GB';set preserve_insertion_order=false")
def save(name,sql):
 f=out/(name+'.parquet')
 if f.exists():raise FileExistsError(f)
 d.sql(f"copy ({sql}) to '{f}' (format parquet,compression zstd)")
 print(name,d.sql(f"select count(*),countif(missing),countif(stale),countif(stale is null),countif(clock_reverse),countif(spread<=0) from '{f}'").fetchall(),flush=True)
p=next(r.glob('999/**/*predict-orderbook*.gz'))
for src in ['pred','estrada','q12','q188','wh']:
 pred=src=='pred'
 g=r/('predict.csv' if pred else 'gamma.csv')
 q=r/(src+'.parquet')
 if pred:
  aux=f"""select id,recv_ms stamp,max(update_ts_ms) src_ms from read_json_auto('{p}',format='newline_delimited',columns={{market_id:'BIGINT',recv_ms:'BIGINT',update_ts_ms:'BIGINT'}}) join '{g}' on id=market_id group by all"""
  extra='src_ms,stamp recv_ms,stamp-src_ms age_ms,null book_ms';keys='id,stamp'
 elif src=='estrada':
  aux=f"""select cast(split_part(slug,'-',4) as bigint) t,outcome='up' u,epoch_ms(recv::timestamptz) stamp,arg_max(epoch_ms(ts::timestamptz),seq) src_ms from '{r}/235/data/book_snapshots/*/*.parquet' where coin='btc' group by all"""
  extra='src_ms,stamp recv_ms,stamp-src_ms age_ms,null book_ms';keys='t,u,stamp'
 elif src.startswith('q'):
  aux=f"""select id,outcome='Up' u,epoch_ms(ts::timestamptz)+999 stamp,quote_age_ms,book_age_ms from '{r}/{src[1:]}/*.parquet' join '{g}' on cid=condition_id"""
  extra='null src_ms,null recv_ms,quote_age_ms age_ms,book_age_ms book_ms';keys='id,u,stamp'
 else:aux=None;extra='stamp src_ms,null recv_ms,null::bigint age_ms,null book_ms'
 join=f'left join ({aux}) using({keys})' if aux else ''
 lo,hi=d.sql(f"select min(t),max(t) from '{q}'").fetchall()[0]
 if src=='estrada':lo,hi=1795888800,1797206100
 sql=f"""with base as (select id,t,win,k,u from '{g}' cross join range(300) r(k) cross join (values(true),(false)) a(u) where t between {lo} and {hi}),
 info as (select '{src}' as panel,id,t,k,u,win up_pay,stamp,a,b,a-b spread,z,n,stamp is null missing,{extra}
 from base left join '{q}' using(t,k,u) {join})
 select *,age_ms>2000 stale,age_ms<0 clock_reverse from info"""
 save(src,sql)
 assert d.sql(f"select count(*) from '{out}/{src}.parquet' where not missing").fetchall()==d.sql(f"select count(*) from '{q}'").fetchall()
