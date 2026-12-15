"""Reattach best bid sizes to R02 quote, by token, timestamp and both prices. No ffill."""
from pathlib import Path
import duckdb as d,sys,tarfile,tempfile,gzip,shutil
r,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
d.sql("set threads=3; set memory_limit='3GB';set timezone='UTC';set preserve_insertion_order=false")
def write(src,day,q):
 p=out/(day+'.parquet')
 if p.exists():return
 sql=f"""with source as ({q}), chosen as (select t,k,u,stamp,a,b,z,if(u,up,down) tok from '{r}/{src}.parquet' join '{r}/gamma.csv' using(t) where k in (78,198) and a>b and b>0 and a<1000 and z>0)
 select t,k,u,stamp,min(siz) sell,count(*) matches from chosen join source using(stamp,tok,a,b,z) group by all"""
 d.sql(f"copy ({sql}) to '{p}.new' (format parquet)")
 Path(str(p)+'.new').rename(p)
 print(day, d.sql(f"select count(*),countif(sell is null),sum(matches>1) from '{p}'").fetchall(),flush=True)
def fields(i):
 return f"round(ask_price[{i}]*1000)::int a,round(bid_price[{i}]*1000)::int b,floor(ask_size[{i}]*100+1e-6)::bigint z,floor(bid_size[{i}]*100+1e-6)::bigint siz"
write('estrada','winter',f"""select epoch_ms(recv::timestamptz) stamp, if(outcome='up',up_token,down_token) tok,{fields(-1)} from '{r}/235/data/book_snapshots/*/*.parquet' x join (select slug,up_token,down_token from '{r}/235/data/markets/*/*.parquet' where coin='btc') m using(slug) where coin='btc' and epoch_ms(recv::timestamptz)//1000%300 in (78,198)""")
for p in sorted((r/'170').glob('*.tar.gz')):
 day=p.name[15:25]
 if '2026-03-30'<=day<'2026-04-11' or (out/(day+'.parquet')).exists():continue
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  with gzip.open(p) as f,tarfile.open(fileobj=f,mode='r|',bufsize=1024*1024) as tar:
   for j,m in enumerate(tar):
    if m.isfile() and m.name.startswith('dataset=books_100ms/'):
     with open(f'{tmp}/{j}.parquet','wb') as h:shutil.copyfileobj(tar.extractfile(m),h,1024*1024)
  write('wh',day,f"""select timestamp_ms stamp,instrument tok,{fields(1).replace('ask_price','side_asks').replace('bid_price','side_bids').replace('ask_size','ask_sizes').replace('bid_size','bid_sizes')} from '{tmp}/*.parquet' where timestamp_ms//1000%300 in (78,198)""")
