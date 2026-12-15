import duckdb as db,json,sys,datetime as dt,collections,hashlib
from pathlib import Path
import pandas as pd
root=Path(sys.argv[1])
db.sql("set threads=4;set memory_limit='9GB';set timezone='UTC'")
def stamp(s):return int(dt.datetime.fromisoformat(s).timestamp())
rows=[]
for f in sorted(root.glob('*.json')):
 for m in json.load(open(f)):
  t=int(m['slug'].split('-')[-1])
  assert m['slug']==f'btc-updown-5m-{t}' and stamp(m['eventStartTime'])==t and stamp(m['endDate'])==t+300
  assert m['closed'] and json.loads(m['outcomes'])==['Up','Down'] and 'greater than or equal' in m['description'] and 'btc-usd' in m['description']
  y=json.loads(m['outcomePrices']);assert y in [['1','0'],['0','1']]
  assert m['orderMinSize']==5 and m['orderPriceMinTickSize'] in [.001,.01]
  rows.append([t,m['id'],m['conditionId'],*json.loads(m['clobTokenIds']),int(y[0]),m['feeSchedule']['rate'],m['orderPriceMinTickSize']])
g=pd.DataFrame(rows,columns='t id cid up down win rate tick'.split()).sort_values('t')
assert all(g[x].is_unique for x in ['t','id','cid']) and len(set(g.up)|set(g.down))==2*len(g)
g.to_csv(root/'labels.csv',index=False)
print('labels',len(g),g.rate.value_counts(),g.tick.value_counts(),flush=True)
db.register('gamma',g)
db.sql("""create table s as select * from read_parquet('"""+str(root)+"""/slots.parquet') where coin='btc' and duration='5m'""")
def show(q):print(db.sql(q).fetchall(),flush=True)
show("""select count(*),count(id),countif(yes_token_id<>up or no_token_id<>down or (resolved_side='Yes')<>win or open_ts<>t or close_ts<>t+300),count(fee_rate) from s left join gamma on cid=condition_id""")
show(f"""select count(*),count(distinct condition_id),countif(yes_ask+no_ask<.99999 or yes_bid>=yes_ask or no_bid>=no_ask),countif(yes_ask is null or no_ask is null) from s join '{root}/book_snapshots.parquet' using(condition_id)""")
show(f"""with tokens as (select condition_id,open_ts,close_ts,unnest([yes_token_id,no_token_id]) token_id from s) select count(*),count(distinct condition_id),countif(ts_ms>=open_ts*1000 and ts_ms<close_ts*1000),countif(taker_buy=1) from tokens join '{root}/pm_trades.parquet' using(token_id)""")
if len(sys.argv)>2:sys.exit()
# Filter out quotes of other windows, including preopen updates. Worst ask at last ms, smallest size for ties.
db.sql("create table trade_map as select id market_id,t,unnest([up,down]) token_id,unnest(['Up','Down']) outcome from gamma where t<1776000000")
show(f"""select source,count(*),countif(timestamp_ms=0),count(t),countif(timestamp_ms>=t*1000 and timestamp_ms<(t+300)*1000),countif(side='BUY') from '{root}/ticks.parquet' left join trade_map using(market_id,token_id,outcome) group by all""")
db.sql(f"""copy (with agg as (
 select ts_ms//1000 sec,market_id, outcome='Up' u,
 max((ts_ms%1000)*2000000000000 + round(best_ask*1000)::bigint*1000000000 +
 round(best_bid*1000)::bigint*1000000 + 999999-least(999999, floor(best_ask_size*100+0.0001)::bigint)) v,
 count(*) n,min(token_id) lo,max(token_id) hi
 from '{root}/orderbook.parquet'
 where best_ask between 0 and 1 and best_bid between 0 and 1 and best_ask_size>=0
 group by all)
 select t,sec-t k,u,v//2000000000000 ms,v//1000000000%2000 a,v//1000000%1000 b,999999-v%1000000 z,n,
 lo=hi and lo=if(u,up,down) ok
 from agg join gamma on id=market_id and sec>=t and sec<t+300
 order by t,k,u) to '{root}/seconds.parquet' (format parquet)""")
show(f"""select count(*),sum(n),count(distinct t),countif(not ok),countif(b>=a),countif(z=0),countif(z>0 and a>b and a<1000),countif(a%10<>0) from '{root}/seconds.parquet'""")
