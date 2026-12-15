"""Build second-clock BTC inputs. Use different columns for exchange and publisher time."""
import pandas as pd,numpy as np,sys,hashlib,gzip,json
from pathlib import Path
import duckdb as db
root,raw,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
checks={a[0]:a[-1] for a in map(str.split,open('inventory.log')) if a[2]=='200'}
def save(df,name):
 db.sql(f"copy df to '{out}/{name}.parquet' (format parquet,compression zstd)")
def check(p):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==checks[p.name]
parts=[]
for f in sorted(raw.glob('*.zip')):
 if f.name not in checks:continue
 check(f);c=Path(str(f)+'.CHECKSUM');check(c);assert c.read_text().split()[0]==checks[f.name]
 s=int(pd.Timestamp(f.stem,tz='UTC').timestamp())
 x=pd.read_csv(f,header=None,usecols=[0,4,6,8]);t=x[0]//1000000
 assert (x[0]==t*1000000).all() and (x[6]==x[0]+999999).all() and (x[4]>0).all()
 assert t.is_unique and t.is_monotonic_increasing and t.between(s,s+86399).all()
 parts.append(pd.DataFrame(dict(sec=t,px=x[4],trades=x[8])))
assert len(parts)==63
a=pd.concat(parts,ignore_index=True);assert a.sec.is_unique
print('spot',len(a),'missing',63*86400-len(a),'no prints',sum(a.trades==0))
v=np.log(a.px).diff().where(a.sec.diff()==1)
a['sigma']=np.sqrt(v.pow(2).rolling(300).mean())
save(a,'spot')
prices=a.set_index('sec').px
g=pd.read_csv(root/'gamma.csv');p=pd.read_csv(root/'predict.csv')
old=pd.read_csv(next((root/'182').glob('*.csv')),usecols=['condition_id','price_to_beat','final_price'])
w=g.merge(old,left_on='cid',right_on='condition_id')
w=w[w.t.isin(prices.index)]
print('182 matched, complete, start and end proxy absolute error median USD',len(w),len(w.dropna()),np.nanmedian(abs(w.price_to_beat-prices.reindex(w.t-1).values)),np.nanmedian(abs(w.final_price-prices.reindex(w.t+299).values)))
for name,labels in [('spring',g[g.t<1780000000]),('winter',g[g.t>=1795888800]),('pred',p)]:
 y=labels.set_index('t').win
 b=prices.reindex(y.index-1).values;e=prices.reindex(y.index+299).values
 ok=np.isfinite(e+b)
 z=(e>b)+((e==b)*(0.5 if name=='pred' else 1))
 print(name,'complete, proxy ties, mismatch vs official',ok.sum(),sum(e==b),sum(ok&(z!=y)))
for name,pat in [('instant','**/BTCUSD-prices*gz'),('pm','**/BTCUSD-twap60s-prices*gz'),('pred','**/*feed1-predict-prices*gz')]:
 q=pd.read_csv(next((root/'999').glob(pat)))
 if name!='pred':
  labels=g[g.t.between(1796774400,1796860799)]
  q=q.assign(sec=q.feed_ts_ms//1000,px=q.value)
 else:
  labels=p
  assert set(q.provider)=={'CHAINLINK'}
  q=q.assign(sec=q.publish_time,px=q.price)
 assert q.sec.is_unique and (q.px>0).all()
 q=q.sort_values('sec');delay=q.recv_ms-1000*q.sec
 print(name,'rows, negative lag, lag ms p50/p99, missing seconds',len(q),sum(delay<0),delay.quantile([.5,.99]).tolist(),86400-len(q))
 save(q[['sec','px','recv_ms']],name)
 px=q.set_index('sec').px
 b=px.reindex(labels.t).values;e=px.reindex(labels.t+300).values
 ok=np.isfinite(b+e)
 z=(e>b)+(e==b)*(.5 if name=='pred' else 1)
 print(name,'both endpoints, payout disagreements',ok.sum(),sum(ok&(z!=labels.win)))
 if name=='pred':
  a=[json.load(open(root/'predict'/f'{i}.json'))['feed'] for i in labels.t]
  u=np.array([x['startPrice'] for x in a]);v=np.array([x['endPrice'] for x in a])
 else:
  m={x['start_sec']:x for x in map(json.loads,gzip.open(next((root/'999').glob('**/BTC-5m-markets*gz'))))}
  u=np.array([float(m[i]['strike_value'])/1e18 if i in m and m[i]['strike_value'] else np.nan for i in labels.t])
  v=np.full_like(u,np.nan)
 for tag,x,y in [('start',b,u),('end',e,v)]:
  valid=np.isfinite(x+y)
  print(name,tag,'numeric reference, abs diff>1e-5',valid.sum(),sum(valid&(abs(x-y)>1e-5)))

import collections
rules=collections.defaultdict(list)
for f in sorted((root/'official').glob('g*.json')):
 for item in json.load(open(f)):
  rules['60s TWAP' if 'TWAP' in item['description'] else 'instant'].append(item['eventStartTime'])
for k,times in rules.items():print(k,len(times),min(times),max(times),sum(v>='2026-11-28' for v in times))
