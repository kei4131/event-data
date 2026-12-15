import requests,hashlib,time,os,sys,json
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(exist_ok=True)
base='https://huggingface.co/datasets/kinzikdza/polymarket-updown-microstructure/resolve/eb4e9fc794c059dd9bef69c98eb4d34e70a5bd83/parquet/'
session=requests.Session()
def fetch(url,p,sha=None):
 for i in range(5):
  try:
   if not p.exists():
    time.sleep(float(os.getenv('DELAY','0.35')))
    r=session.get(url,timeout=100);r.raise_for_status()
    if not sha:assert isinstance(r.json(),list) and r.json()
    tmp=p.with_suffix('.part');tmp.write_bytes(r.content);tmp.replace(p)
   if sha:assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,p
   return
  except requests.RequestException as e:
   print(p,type(e),flush=True);time.sleep(2**i)
 raise RuntimeError(p)
for line in Path('manifests/raw.sha256').read_text().splitlines():
 h,f=line.split();fetch(base+f,root/f,h)
for start,end in [(1774847400,1775853901),(1779847200,1782325201)]:
 for t in range(start,end,30000):
  u='https://gamma-api.polymarket.com/markets?closed=true&limit=100'+''.join('&slug=btc-updown-5m-'+str(n) for n in range(t,min(t+30000,end),300))
  fetch(u,root/f'{t}.json')
for line in Path('manifests/large.sha256').read_text().splitlines():
 h,f=line.split();p=root/f
 url='https://huggingface.co/datasets/BrockMisner/polymarket-btc-updown/resolve/c0209a1f9930caf677648479b84b62ea3a6864b5/data/'+p.stem+'/crypto=BTC/timeframe=5-minute/part-0.parquet'
 if not p.exists():
  tmp=p.with_suffix('.part')
  for i in range(8):
   pos=tmp.stat().st_size if tmp.exists() else 0
   try:
    time.sleep(float(os.getenv('DELAY','0.35')))
    with session.get(url,headers={'Range':f'bytes={pos}-'},stream=True,timeout=120) as r:
     r.raise_for_status()
     if r.status_code==206:assert r.headers['Content-Range'].startswith(f'bytes {pos}-')
     with tmp.open('ab' if r.status_code==206 else 'wb') as out:
      for chunk in r.iter_content(1024**2):out.write(chunk)
    break
   except requests.RequestException:time.sleep(2**i)
  with tmp.open('rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()==h
  tmp.rename(p)
 with p.open('rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()==h
