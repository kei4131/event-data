import sys,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd,duckdb as d
r,b=map(Path,sys.argv[1:])
for line in open('../r02/inputs.sha256'):
 h,k=line.split()
 with open(r/k,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
for key in ['spot','pm','instant','pred']:
 q=d.sql(f"select count(*),count(distinct sec),bit_xor(hash(t)) from '{b}/{key}.parquet' t").fetchall()
 assert str(q) in Path('../r03/checks.log').read_text()
def read(k):return d.sql(f"select * from '{b}/{k}.parquet' order by sec").df().set_index('sec')
a=read('instant');w=read('pm');s=read('spot')
for name,v in [('raw',a.px),('60post',a.px.rolling(60).mean()),('60pre',a.px.rolling(60).mean().shift()),('proxy',s.px.rolling(60).mean().shift())]:
 gap=(v.reindex(w.index)-w.px).abs().dropna()
 print(name,len(gap),round(gap.mean(),5),round(gap.max(),5),sum(gap<1e-6))
for name in ['estrada','pred']:
 f=read('pm' if name=='estrada' else name)
 df=d.sql(f"""select t,k,stamp,(a+b)/2000 mid from '{r}/{name}.parquet' where t>=1796774400 and t<1796860800 and u and a>b and b>0 and a<1000 and z>0 order by t,k""").df()
 def asof(z):
  return pd.merge_asof(pd.DataFrame(dict(at=z)),f.reset_index().sort_values('recv_ms'),left_on='at',right_on='recv_ms',tolerance=2000).px
 prior=df.groupby('t').stamp.shift()
 ret=np.log(asof(df.stamp)/asof(prior.fillna(df.stamp).astype('int64')))
 move=df.groupby('t').mid.diff()
 ok=(df.groupby('t').k.diff()==1)&ret.notna()
 print(name,'same interval',sum(ok),sum(ret[ok]!=0),round(move[ok].corr(ret[ok]),6))
