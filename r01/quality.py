import json,sys,hashlib
from pathlib import Path
import pandas as pd,duckdb as d
r=Path(sys.argv[1]);d.sql("set threads=3;set memory_limit='4GB'")
def show(q):print(d.sql(q).fetchall(),flush=True)
for name in ['wh','q12','q188','estrada','pred','cross']:
 f=r/(name+'.parquet')
 print(name,flush=True)
 show(f"""select count(*),sum(n),count(distinct t),countif(b>=a),countif(a-b>20),countif(z<=0 or z is null),countif(k<0 or k>=300 or stamp//1000<>t+k),countif(a<0 or a>1000),bit_xor(hash(t,k,u,stamp,a,b,z,n)) from '{f}'""")
 assert d.sql(f"select count(*) from '{f}' where k<0 or k>=300 or stamp//1000<>t+k").fetchall()[0][0]==0
show(f"select count(*),countif(ws is not null and abs(ws-stamp)<=100),countif(abs(ws-stamp)<=100 and abs(wa-a/1000)<0.00001),countif(abs(ws-stamp)<=100 and abs(wa-a/1000)<0.00001 and abs(rawz-wz)<.01) from '{r}/cross.parquet' where b>0 and a>b and a<1000 and z>0")
show(f"select count(*),sum(n),sum(disorder) from '{r}/days/*.parquet'")
show(f"select count(*),countif(g.win<>s.label_up) from '{r}/182/*.csv' s join read_csv_auto('{r}/gamma.csv') g on g.cid=s.condition_id")
show(f"select count(*),countif(g.win<>(s.winning_outcome='Up')) from '{r}/153/markets.parquet' s join read_csv_auto('{r}/gamma.csv') g on g.cid=s.market_id")
g=pd.read_csv(r/'gamma.csv');p=pd.read_csv(r/'predict.csv')
assert g.t.is_unique and g.cid.is_unique and set(g.win)=={0,1}
assert p.id.is_unique and len(p)==288 and (p.rate==.02).all()
for key in ['gamma','predict']:
 print(key,hashlib.sha256((r/(key+'.csv')).read_bytes()).hexdigest())
show(f"""select count(*) from (select distinct t,stamp//1000-t k,u from '{r}/tape.parquet') x anti join '{r}/cross.parquet' y using(t,k,u)""")
show(f"""select count(*) from '{r}/wh.parquet' x anti join '{r}/cross.parquet' y using(t,k,u) where x.t>=1774847400 and x.t<1775853900 and x.a>x.b and x.b>0 and x.a<1000 and x.z>0""")
show(f"select countif(wa>0 and wb>0 and wa<1 and wa>wb and wz>0) from '{r}/cross.parquet' where z=0")
for name,h in [('gamma','333b21ca47aa4ff73193b86b11843ec557460399bef4c4a20e0a4ae5e5410c4e'),('predict','8186e3a5c22d4c595f7d2b9cdbf2507198a31d0b5778b9f95f72ef79cd4a1f19')]:
 assert hashlib.sha256((r/(name+'.csv')).read_bytes()).hexdigest()==h
for c,n in [('k','markets'),('t','trades')]:
 x=sum([json.load(open(f))[n] for f in (r/'official').glob(c+'*.json')],[])
 print(n,len(x),len(set(i['ticker' if c=='k' else 'trade_id'] for i in x)))
print('PASS')
