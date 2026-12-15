import requests
for url in ['https://huggingface.co/api/datasets/Ligengxin96/polymarket-predict-fun-tick-data','https://huggingface.co/api/datasets/estradax/polymarket-5m-updown','https://gamma-api.polymarket.com/events/slug/btc-updown-5m-1796774400','https://data-api.polymarket.com/trades?limit=1','https://docs.polymarket.com/nex/market-feed-sequencing.md','https://dev.predict.fun/']:
 try:
  with requests.get(url,timeout=7,stream=True) as r:
   b=r.raw.read(500000,decode_content=True)
   print(url,r.status_code,len(b),flush=True)
   if r.ok and 'datasets/' in url:
    f=__import__('json').loads(b)
    names=[a['rfilename'] for a in f['siblings']]
    print(f['sha'],len(names),names[:4],names[-2:],[x for x in names if 'binance' in x.lower()][:2])
   if r.ok and 'trades?' in url:print(list(__import__('json').loads(b)[0]))
   if r.ok and 'gamma-' in url:print(__import__('json').loads(b)['description'][:400])
 except Exception as e:print(type(e).__name__)
