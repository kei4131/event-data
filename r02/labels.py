import requests,sys,time,json,re,concurrent.futures as cf
from pathlib import Path
root=Path(sys.argv[1])/'labels_only';root.mkdir(exist_ok=True)
def get(t):
 slug='btc-updown-5m-'+str(t);url='https://predict.fun/market/'+slug
 p=root/f'{t}.json'
 if p.exists():return
 for k in range(4):
  time.sleep(.6*2**k)
  try:
   r=requests.get(url,timeout=25)
   if r.status_code in (403,404):break
   r.raise_for_status()
   s=r.text.replace('\\"','"')
   i=re.search(r'\{"id":"\d+","decimalPrecision":',s).start()
   a=json.JSONDecoder().raw_decode(s[i:])[0]
   m=json.JSONDecoder().raw_decode(s[s.index('{"marketId":"'+a['id']+'","priceFeedId"'):])[0]
   assert a['category']['id']==slug and 'btc-usdt-topofbook-datalink' in s and '50-50' in s
   data={x:a[x] for x in ('id','decimalPrecision','makerFeeBps','takerFeeBps','status','resolution','outcomes')}
   p.write_text(json.dumps(dict(url=url,t=t,feed=m,**data),sort_keys=True));return
  except (requests.RequestException,AttributeError,ValueError,KeyError,AssertionError):continue
 print('failed',t,flush=True)
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(get,range(1796860800,1797120000,300)))
