import time,requests,json,websocket,datetime
t=int(time.time())//300*300
m=requests.get(f'https://gamma-api.polymarket.com/events/slug/btc-updown-5m-{t}',timeout=10).json()['markets'][0]
ids=json.loads(m['clobTokenIds']);print('UTC start',t,m['conditionId'])
for tok in ids:
 start=time.monotonic()
 r=requests.get('https://clob.polymarket.com/book',params={'token_id':tok},timeout=10)
 a=r.json();print(r.status_code,round(1000*(time.monotonic()-start)),list(a),a.get('timestamp'),a.get('asks',[None])[-1:])
try:
 s=websocket.create_connection('wss://ws-subscriptions-clob.polymarket.com/ws/market',timeout=6)
 s.send(json.dumps(dict(assets_ids=ids,type='market',custom_feature_enabled=True)))
 seen=set();start=time.monotonic()
 while time.monotonic()-start<8:
  x=json.loads(s.recv())
  for item in x if isinstance(x,list) else [x]:
   kind=item.get('event_type')
   if kind not in seen:print(kind,list(item),item.get('timestamp'),time.time_ns()//1000000);seen.add(kind)
  if 'last_trade_price' in seen:break
 s.close()
except Exception as e:print(type(e).__name__,str(e)[:70])
