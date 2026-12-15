from pathlib import Path
import sys,datetime as dt,json,time,requests,concurrent.futures as cf
root=Path(sys.argv[1])/'official';root.mkdir(exist_ok=True)
def save(name,u):
 p=root/name
 if not p.exists():
  for i in range(5):
   time.sleep(.32*2**i)
   try:
    r=requests.get(u,timeout=40);r.raise_for_status();a=r.json()
    if 'data-api' in u:a=[{k:x.get(k) for k in ['condition_id','token_id','side','price','size','timestamp']} for x in a['data']]
    p.write_text(json.dumps(a));break
   except (requests.RequestException,ValueError):continue
  else:print('FAILED',name,flush=True);return []
 return json.loads(p.read_text())
def t(s):return int(dt.datetime.fromisoformat('2026-'+s+'+00:00').timestamp())
def gamma(pair):
 start,end=pair
 return save(f'g{start}.json','https://gamma-api.polymarket.com/markets?closed=true&limit=100'+''.join('&slug=btc-updown-5m-'+str(n) for n in range(start,end,300)))
jobs=[]
for s,e in [('03-27T00','05-25T00'),('06-15T00','06-16T00'),('08-07T11','08-07T12'),('10-20T00','10-21T00'),('11-28T18','12-14T00')]:
 for i in range(t(s),t(e),30000):jobs.append((i,min(i+30000,t(e))))
with cf.ThreadPoolExecutor(4) as pool:markets=sum(list(pool.map(gamma,jobs)),[])
print('gamma',len(markets),flush=True)
for i,m in enumerate(sorted(markets,key=lambda x:x['slug'])[::1000]):
 save(f'p{i}.json','https://data-api.polymarket.com/v2/trades?condition='+m['conditionId']+'&limit=100')
url='https://external-api.kalshi.com/trade-api/v2/historical/'
cursor=''
for i in range(6):
 a=save(f'k{i}.json',url+'markets?series_ticker=KXBTC15M&limit=1000'+cursor)
 if not a:break
 cursor='&cursor='+a['cursor']
 save(f't{i}.json',url+'trades?limit=1000&ticker='+a['markets'][-1]['ticker'])
