import requests,time,sys,json
from pathlib import Path
out=Path(sys.argv[1])/'gate02';out.mkdir(exist_ok=True)
for term in ['事件合约手续费','事件合约费率','事件合约','Event Contracts','Prediction Markets']:
 for page in range(1,11):
  p=out/f'{term}{page}.json'
  if p.exists():continue
  time.sleep(.6)
  r=requests.post('https://api.gateio.ws/api/v4/ann/list_article',json=dict(title_query=term,lang='en' if term.isascii() else 'cn',size='50',page=str(page)),timeout=25)
  if not r.ok:break
  a=r.json()['data']['list']
  if not a:break
  p.write_text(json.dumps([{k:x.get(k) for k in ['title','brief','url','id','release_timestamp']} for x in a],ensure_ascii=False))
