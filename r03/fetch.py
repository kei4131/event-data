import datetime as dt,hashlib,requests,sys,time,concurrent.futures as cf
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def one(pair):
 name,url=pair;p=root/name
 if not p.exists():
  for j in range(3):
   try:
    a=requests.get(url,timeout=45)
    if a.status_code in [401,403,404,429]:return name,url,a.status_code,len(a.content),sha(a.content)
    a.raise_for_status();p.write_bytes(a.content);break
   except requests.RequestException:time.sleep(2+j)
 if not p.exists():return name,url,'failed',0,'-'
 b=p.read_bytes();return name,url,200,len(b),sha(b)
start=dt.date(2026,3,27)
dates=[str(start+dt.timedelta(days=i)) for i in range(59) if i<3 or i>=15]+[str(dt.date(2026,11,28)+dt.timedelta(days=i)) for i in range(16)]
if __name__=='__main__':
 files=[x.split() for x in Path('urls.txt').read_text().splitlines() if not x.startswith('bin ')]
 for day in dates:
  for end in ['', '.CHECKSUM']:files.append((day+'.zip'+end,f'https://data.binance.vision/data/spot/daily/klines/BTCUSDT/1s/BTCUSDT-1s-{day}.zip'+end))
 with cf.ThreadPoolExecutor(4) as pool:
  for row in pool.map(one,files):print(*row,flush=True)
 for day in dates:
  p=root/(day+'.zip')
  if p.exists() and Path(str(p)+'.CHECKSUM').exists():assert sha(p.read_bytes())==Path(str(p)+'.CHECKSUM').read_text().split()[0]
