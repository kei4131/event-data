"""Optional live GET checks. Do not persist individual trader data."""
from pathlib import Path
import requests,time
base='https://external-api.kalshi.com/trade-api/v2/'
urls=dict(line.split() for line in Path('docs/probes.txt').read_text().splitlines())
urls.update(kseries=base+'series/KXBTC15M',khistory=base+'historical/markets?series_ticker=KXBTC15M&limit=1000',ktrades=base+'historical/trades?ticker=KXBTC15M-26OCT151945-45&limit=1000')
for key,u in urls.items():
 time.sleep(.5)
 r=requests.get(u,timeout=30)
 print(key,r.status_code,[(k,len(v)) for k,v in r.json().items() if isinstance(v,list)] if r.ok else '')
