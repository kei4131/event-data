"""Use UTC seconds throughout. No settlement fields enter the quote tables."""
import sys,json,gzip,datetime as dt
from pathlib import Path
import pandas as pd,duckdb as d
r=Path(sys.argv[1]);d.sql("set threads=3;set memory_limit='5GB';set timezone='UTC';set preserve_insertion_order=false")
def count(q):print(d.sql(q).fetchall(),flush=True)
def epoch(s):return int(dt.datetime.fromisoformat(s).timestamp())
def write(name,q):
 d.sql(f"copy ({q}) to '{r}/{name}.parquet' (format parquet, compression zstd)")
 print(name,flush=True)
 count(f"select count(*), count(distinct t),min(t),max(t),sum(n),countif(a>b and b>0 and a<1000 and z>0) from '{r}/{name}.parquet'")
rows=[]
for f in sorted((r/'official').glob('g*.json')):
 for x in json.load(open(f)):
  t=int(x['slug'].split('-')[-1]);fee=x['feeSchedule']
  assert epoch(x['eventStartTime'])==t and epoch(x['endDate'])==t+300 and x['closed']
  assert 'greater than or equal' in x['description'] and 'btc-usd' in x['description'] and json.loads(x['outcomes'])==['Up','Down']
  y=json.loads(x['outcomePrices']);assert sorted(y)==['0','1'] and x['orderMinSize']==5
  rows.append([t,x['id'],x['conditionId'],*json.loads(x['clobTokenIds']),int(y[0]),fee['rate'],fee['exponent']])
g=pd.DataFrame(rows,columns='t id cid up down win rate power'.split()).sort_values('t')
assert g.t.is_unique and g.cid.is_unique and g.id.is_unique and len(set(g.up)|set(g.down))==2*len(g)
g.to_csv(r/'gamma.csv',index=False);d.register('g',g)
def bbo():return 'round(a0*1000)::int a,round(b0*1000)::int b, floor(z0*100+1e-6)::bigint z'
def predict():
 books=next(r.glob('999/**/*predict-orderbook*.gz'))
 markets=next(r.glob('999/**/predict-markets*.gz'))
 archive={x['market_id']:x for x in map(json.loads,gzip.open(markets))}
 p=[]
 for f in sorted((r/'predict').glob('*.json')):
  x=json.load(open(f));m=x['feed'];a=archive[int(x['id'])];t=x['t']
  assert a['start_sec']==t and a['end_sec']==t+300 and a['category_slug']==x['url'].split('/')[-1]
  assert m['priceFeedProvider']=='CHAINLINK' and m['priceFeedSymbol']=='BTCUSDT'
  assert float(a['start_price'])==m['startPrice'] and float(a['end_price'])==m['endPrice']
  assert [y['node']['name'] for y in x['outcomes']['edges']]==['Up','Down']
  y=(m['endPrice']>m['startPrice'])+.5*(m['endPrice']==m['startPrice'])
  assert x['status']=='RESOLVED' and x['resolution']['name']==('Up' if y==1 else 'Down' if y==0 else 'Tie')
  p.append([t,x['id'],y,x['takerFeeBps']/10000,x['makerFeeBps'],x['decimalPrecision']])
 p=pd.DataFrame(p,columns='t id win rate maker precision'.split());assert len(p)==288 and p.id.is_unique
 p.to_csv(r/'predict.csv',index=False);d.register('pr',p)
 d.sql(f"""create temp table pb as select market_id,recv_ms,update_ts_ms,
 payload.asks[1][1] a0,payload.bids[1][1] b0,payload.asks[1][2] az,payload.bids[1][2] bz
 from read_json_auto('{books}',format='newline_delimited',columns={{market_id:'BIGINT',recv_ms:'BIGINT',update_ts_ms:'BIGINT',payload:'STRUCT(asks DOUBLE[][],bids DOUBLE[][])'}})""")
 count('select count(*),countif(update_ts_ms>recv_ms),median(recv_ms-update_ts_ms),max(recv_ms-update_ts_ms),countif(a0<=b0) from pb')
 write('pred',f"""with b as (select t,recv_ms//1000-t k,recv_ms stamp,a0,b0,az,bz,count(*) over w n
 from pb join pr on market_id=id::bigint where recv_ms//1000>=t and recv_ms//1000<t+300
 window w as (partition by t,recv_ms//1000)
 qualify row_number() over(partition by t,recv_ms//1000 order by recv_ms desc,update_ts_ms desc,a0 desc,b0 desc,az,bz)=1)
 select t,k,u,stamp,{bbo()},n from (select t,k,stamp,n,true u,a0,b0,az z0 from b union all select t,k,stamp,n,false,1-b0,1-a0,bz from b)""")
 trades=next(r.glob('999/**/*predict-trades*.gz'))
 write('predict_trades',f"""select t,ts_ms stamp, payload.taker.outcomeIndex=1 u,round(payload.taker.price::double/1e15)::int a,0 b,0 z,1 n
 from read_json_auto('{trades}',format='newline_delimited',columns={{market_id:'BIGINT',ts_ms:'BIGINT',payload:'STRUCT(taker STRUCT(price VARCHAR,outcomeIndex INTEGER,side VARCHAR))'}})
 join pr on market_id=id::bigint where ts_ms//1000>=t and ts_ms//1000<t+300 and payload.taker.side='Bid'""")
def rabbit(i):
 src=f"'{r}/{i}/*.parquet'"
 count(f"select count(*),sum(trades),countif(g.cid is not null),countif(asset_id<>if(outcome='Up',up,down)),countif(winning_outcome<>if(win=1,'Up','Down')) from {src} left join g on condition_id=cid")
 write('q'+str(i),f"""select t,epoch(ts)::bigint-t k,outcome='Up' u,epoch_ms(ts::timestamptz)+999 stamp,{bbo()},1 n from
 (select *,ask_price a0,bid_price b0,ask_size z0 from {src} join g on condition_id=cid where asset_id=if(outcome='Up',up,down)
 and epoch(ts)>=t and epoch(ts)<t+300 and book_valid and bbo_count>0 and quote_age_ms between 0 and 999 and book_age_ms between 0 and 999)""")
def es():
 path=r/'235/data'
 d.sql(f"""create temp table em as select slug,t from '{path}/markets/*/*.parquet' join g on condition_id=cid and up_token=up and down_token=down where coin='btc' and epoch(round_start)=t and epoch(round_end)=t+300""")
 count('select count(*),count(distinct t) from em')
 count(f"select state,count(*) from '{path}/connections/*/*.parquet' group by all")
 d.sql(f"""create temp table compact as select t, epoch_ms(recv::timestamptz)//1000-t k,epoch_ms(recv::timestamptz) stamp,outcome='up' u,
 ask_price[-1] a0,bid_price[-1] b0,ask_size[-1] z0,seq
 from '{path}/book_snapshots/*/*.parquet' join em using(slug) where coin='btc' and epoch_ms(recv::timestamptz)//1000>=t and epoch_ms(recv::timestamptz)//1000<t+300""")
 write('estrada',f"""select t,k,u,stamp,{bbo()},count(*) over(partition by t,k,u) n from compact
 qualify row_number() over(partition by t,k,u order by stamp desc,seq desc)=1""")
 count(f"select count(*),count(distinct t) from '{path}/trades/*/*.parquet' join em using(slug) where coin='btc' and epoch_ms(recv::timestamptz)//1000>=t and epoch_ms(recv::timestamptz)//1000<t+300")
def wh():
 assert len(list((r/'days').glob('*.parquet')))==59
 write('wh',f"""select t,sec-t k,tok=up u,stamp,{bbo()},n from (select t,sec,tok,up,stamp,v.a a0,v.b b0,-v.neg z0,n
 from '{r}/days/*.parquet' x join g using(id,cid) where tok in (up,down) and sec>=t and sec<t+300 and disorder=0)
 qualify row_number() over(partition by t,sec,tok order by stamp desc,a0 desc,b0 desc,z0)=1""")
for op in sys.argv[2:]:
 {'pred':predict,'rabbit':lambda:[rabbit(i) for i in [12,188]],'es':es,'wh':wh}[op]()
